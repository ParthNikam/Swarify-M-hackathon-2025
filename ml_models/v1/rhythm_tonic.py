import numpy as np
import librosa
import scipy.signal


# Reuse tonic detection logic (pyin fallback). If you have crepe installed, plug it in similarly.
def estimate_pitch_tonic(f0_array_hz):
    # Clean and compute modal tonic on log scale
    f0 = np.array(f0_array_hz)
    f0 = f0[(f0 > 50) & (f0 < 2000)]
    if f0.size == 0:
        return None
    logf = np.log2(f0)
    hist, bins = np.histogram(logf, bins=200)
    bin_idx = np.argmax(hist)
    tonic_log2 = 0.5 * (bins[bin_idx] + bins[bin_idx+1])
    return 2 ** tonic_log2


def estimate_ctonic(y, sr, bins_per_octave=120):
    """
    Estimate the computed tonic (ctonic) frequency from an audio signal.
    Based on the dominant CQT bin energy in log-frequency space.
    """
    # Compute Constant-Q Transform (log-frequency representation)
    C = np.abs(librosa.cqt(y, sr=sr, hop_length=512, bins_per_octave=bins_per_octave, n_bins=7*bins_per_octave))
    fmin_hz = float(librosa.note_to_hz('C1'))
    freqs = librosa.cqt_frequencies(n_bins=C.shape[0], fmin=fmin_hz, bins_per_octave=bins_per_octave)

    # Mean energy across time per frequency bin
    energy_profile = C.mean(axis=1)

    # Find the frequency bin with maximum mean energy
    ctonic_freq = freqs[np.argmax(energy_profile)]

    return ctonic_freq


def estimate_f0(y, sr, fmin=50, fmax=1000):
    # returns f0 per frame (with NaNs for unvoiced)
    f0, voiced_flag, voiced_probs = librosa.pyin(y, fmin=fmin, fmax=fmax, sr=sr)
    return f0  # array length = frames


def infer_beats_and_cycle(y, sr, hop_length=512, aggregate_beats_for_cycle_max_lag=64):
    # 1) onset envelope & beats
    onset_env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop_length)
    # tempo and beat frames
    tempo, beat_frames = librosa.beat.beat_track(onset_envelope=onset_env, sr=sr, hop_length=hop_length)
    beat_times = librosa.frames_to_time(beat_frames, sr=sr, hop_length=hop_length)

    # If beat detection failed, return minimal info
    if len(beat_times) < 2:
        return {
            "bpm": float(tempo) if tempo is not None else None,
            "beat_times": beat_times,
            "beats_per_cycle": None,
            "duration_per_cycle": None,
            "sub_beats": None,
            "onset_env": onset_env
        }

    # 2) sample onset_env at beat frames -> beat-level energy sequence
    print(type(beat_frames))
    beat_strength = librosa.util.sync(onset_env, beat_frames.tolist(), aggregate=np.sum)  # one value per beat

    # detrend / normalize
    bs = beat_strength - np.mean(beat_strength)
    if np.all(np.isclose(bs, 0)):
        bs = beat_strength

    # 3) autocorrelation to find cycle length in beats
    ac = np.correlate(bs, bs, mode='full')
    ac = ac[ac.size // 2:]  # keep non-negative lags
    # zero out lag 0
    ac[0] = 0.0

    # search for peaks in autocorr to identify cycle lag (in beats)
    # limit search to a reasonable max lag (e.g., up to aggregate_beats_for_cycle_max_lag beats)
    max_lag = min(aggregate_beats_for_cycle_max_lag, len(beat_strength) - 1)
    if max_lag < 2:
        beats_per_cycle = None
    else:
        ac_search = ac[1:max_lag+1]  # lags 1..max_lag
        if np.all(ac_search == 0):
            beats_per_cycle = None
        else:
            peak_locs, _ = scipy.signal.find_peaks(ac_search)
            if peak_locs.size == 0:
                # fallback: pick lag with max autocorrelation
                lag_idx = int(np.argmax(ac_search)) + 1
            else:
                # pick the highest peak (strongest periodicity)
                peak_strengths = ac_search[peak_locs]
                best_peak_idx = peak_locs[np.argmax(peak_strengths)]
                lag_idx = int(best_peak_idx) + 1
            beats_per_cycle = float(lag_idx)

    # 4) duration per cycle
    beat_period_sec = np.median(np.diff(beat_times)) if len(beat_times) > 1 else None
    if beat_period_sec is None:
        beat_period_sec = 0.001 
        
    duration_per_cycle = beats_per_cycle * beat_period_sec if (beats_per_cycle is not None and beat_period_sec is not None) else None

    # 5) sub-beats estimation:
    # For each beat interval, count number of significant onsets inside it and take median.
    # This gives typical subdivision per beat.
    onset_frames = librosa.onset.onset_detect(onset_envelope=onset_env, sr=sr, hop_length=hop_length, backtrack=False)
    onset_times = librosa.frames_to_time(onset_frames, sr=sr, hop_length=hop_length)
    # count onsets in each beat interval
    sub_counts = []
    beat_edges = np.concatenate([beat_times, [beat_times[-1] + max(beat_period_sec, 0.001)]])
    for i in range(len(beat_times)):
        start = beat_edges[i]
        end = beat_edges[i+1]
        count = np.sum((onset_times >= start) & (onset_times < end))
        sub_counts.append(int(count))
    # If counts are mostly zero due to smooth melodic lines, try finer subdivision using energy peaks
    if len(sub_counts) == 0:
        sub_beats = None
    else:
        # remove zeros (no onset) when computing median; zeros may indicate legato singing
        nonzero = [c for c in sub_counts if c > 0]
        if len(nonzero) == 0:
            # fall back to tatum estimation: median IOI relative to beat period
            # compute IOIs
            if onset_times.size < 2:
                sub_beats = None
            else:
                iois = np.diff(onset_times)
                median_ioi = float(np.median(iois))
                if beat_period_sec is not None and median_ioi > 0:
                    sub_beats = max(1.0, round(beat_period_sec / median_ioi))
                else:
                    sub_beats = None
        else:
            sub_beats = float(np.median(nonzero))

    return {
        "bpm": float(tempo),
        "beat_times": beat_times,
        "beats_per_cycle": beats_per_cycle,
        "duration_per_cycle": duration_per_cycle,
        "sub_beats": sub_beats,
        "onset_env": onset_env
    }


def estimate_tonic_and_rhythm(audio_path):
    y, sr = librosa.load(audio_path, sr=22500, mono=True)

    ctonic = estimate_ctonic(y, sr)
    # --- F0 / tonic
    f0 = estimate_f0(y, sr)
    # take only voiced entries
    f0_voiced = f0[~np.isnan(f0)]
    pitch_tonic = estimate_pitch_tonic(f0_voiced) if f0_voiced.size > 0 else None
    shift_ratio = (ctonic / pitch_tonic) if pitch_tonic is not None else None

    # --- rhythm / tempo / cycle
    rhythm = infer_beats_and_cycle(y, sr)

    out = {
        "f0": f0,
        "pitch_tonic": float(pitch_tonic) if pitch_tonic is not None else None,
        "ctonic": float(ctonic),
        "shift_ratio": float(shift_ratio) if shift_ratio is not None else None,
        "bpm": rhythm["bpm"],
        "beats_per_cycle": rhythm["beats_per_cycle"],
        "duration_per_cycle": rhythm["duration_per_cycle"],
        "sub_beats": rhythm["sub_beats"],
        "beat_times": rhythm["beat_times"],
        "onset_env": rhythm["onset_env"]
    }

    return out

