"""
Swara Predictor

Usage:
    python swara_predictor.py --input path/to/audio.wav --tonic 0

Features:
- Load an audio file
- Split into 10-second chunks
- Use CREPE to estimate pitch (time, f0, confidence)
- Detect onsets inside each chunk (librosa)
- Segment pitch curve by onsets
- Estimate tonic (if not provided) by finding the peak in the pitch-class (cents modulo octave)
- Fold pitches into tonic, convert to cents
- Map folded cents to nearest swara (Sa, Re, Ga, Ma, Pa, Dha, Ni) using major-scale semitone degrees
- Output a CSV and pretty-print per-segment results

Notes / Requirements:
    pip install numpy scipy librosa soundfile crepe

This script avoids hard assumptions about "shruti" tuning and instead maps to a 12-tone octave and a basic heptatonic mapping (major-mode degrees). You can modify the swara cent targets to fit different raga tunings.

"""

import argparse
import os
import math
import numpy as np
import soundfile as sf
import librosa
import crepe
import csv
from typing import List, Tuple

# ---- Utilities ----

def hz_to_cents(hz: np.ndarray, ref_hz: float = 10.0) -> np.ndarray:
    """Convert frequency array (Hz) to cents relative to ref_hz (default 10 Hz to avoid negative infinities).
    cents = 1200 * log2(hz / ref)
    """
    hz = np.array(hz)
    with np.errstate(divide='ignore', invalid='ignore'):
        cents = 1200.0 * np.log2(hz / ref_hz)
    return cents


def cents_to_hz(cents: np.ndarray, ref_hz: float = 10.0) -> np.ndarray:
    return ref_hz * (2.0 ** (cents / 1200.0))


def fold_into_octave_cents(cents: np.ndarray) -> np.ndarray:
    """Fold cents into range [0, 1200) (modulo one octave)
    """
    return np.mod(cents, 1200.0)


# ---- Tonic estimation ----

def estimate_tonic_from_frequencies(freqs: np.ndarray, sr: int = 44100) -> float:
    """Estimate tonic class (position inside octave) in cents.
    Returns tonic_offset_cents (value in [0,1200)) which represents the modal pitch-class across the audio.

    Strategy:
    - Convert freqs->cents (relative to 10 Hz)
    - Reduce modulo 1200 to get pitch-class
    - Build histogram and take the bin with maximum mass (weighted by confidence if available)
    """
    freqs_clean = freqs[np.isfinite(freqs) & (freqs > 0)]
    if len(freqs_clean) == 0:
        return 0.0
    cents = hz_to_cents(freqs_clean, ref_hz=10.0)
    pc = fold_into_octave_cents(cents)
    # histogram
    bins = 120
    h, edges = np.histogram(pc, bins=bins, range=(0.0, 1200.0))
    peak_idx = np.argmax(h)
    tonic_offset = (edges[peak_idx] + edges[peak_idx + 1]) / 2.0
    return tonic_offset


# ---- Swara mapping ----
# Map nearest semitone in the major heptatonic positions (in cents relative to tonic)
SWARA_DEGREES = {
    0: 'Sa',   # 0
    200: 'Re', # 2 semitones
    400: 'Ga', # 4 semitones
    500: 'Ma', # 5 semitones
    700: 'Pa', # 7 semitones
    900: 'Dha',# 9 semitones
    1100: 'Ni' # 11 semitones
}
SWARA_CENTS = np.array(sorted(list(SWARA_DEGREES.keys())))
SWARA_NAMES = [SWARA_DEGREES[c] for c in SWARA_CENTS]


def cents_to_swara(cents_from_tonic: float) -> Tuple[str, float]:
    """Given cents distance from tonic (0..1200), map to nearest swara and return (name, distance_to_target_cents)
    """
    # fold into [0,1200)
    c = float(np.mod(cents_from_tonic, 1200.0))
    diffs = np.abs(SWARA_CENTS - c)
    idx = int(np.argmin(diffs))
    return SWARA_NAMES[idx], float(diffs[idx])


# ---- Core processing ----

def process_file(path: str, chunk_len_s: int = 10, sr: int = 22050, tonic_provided_hz: float = None, output_csv: str = None):
    y_full, sr_native = sf.read(path)
    # if multi-channel, convert to mono
    if y_full.ndim > 1:
        y_full = np.mean(y_full, axis=1)
    # resample if needed
    if sr_native != sr:
        y = librosa.resample(y_full, orig_sr=sr_native, target_sr=sr)
    else:
        y = y_full

    duration = len(y) / sr
    num_chunks = max(1, int(math.ceil(duration / float(chunk_len_s))))

    results = []

    # Pre-collect all pitches for tonic estimation if tonic not provided
    all_freqs = []
    for i in range(num_chunks):
        start = int(i * chunk_len_s * sr)
        end = int(min(len(y), (i + 1) * chunk_len_s * sr))
        chunk = y[start:end]
        if len(chunk) == 0:
            continue
        # crepe.predict expects float32
        times, frequencies, confidences, activation = crepe.predict(chunk, sr, viterbi=True)
        # times are relative to chunk start (in seconds)
        # store frequencies
        all_freqs.append(frequencies)
    if tonic_provided_hz is None:
        all_freqs_concat = np.concatenate(all_freqs) if len(all_freqs) > 0 else np.array([])
        tonic_offset_cents = estimate_tonic_from_frequencies(all_freqs_concat, sr=sr)
    else:
        # compute what tonic offset would be if tonic_provided_hz is considered 'Sa'
        tonic_offset_cents = np.mod(hz_to_cents(np.array([tonic_provided_hz]), ref_hz=10.0)[0], 1200.0)

    # We'll convert all pitches to cents relative to tonic (i.e., subtract tonic offset mod 1200)

    # Re-process chunks to create segment-level outputs (this keeps memory use moderate)
    for i in range(num_chunks):
        start_seconds = i * chunk_len_s
        start = int(start_seconds * sr)
        end = int(min(len(y), (i + 1) * chunk_len_s * sr))
        chunk = y[start:end]
        if len(chunk) < 1024:
            continue

        # onset detection inside chunk
        onset_frames = librosa.onset.onset_detect(y=chunk, sr=sr, backtrack=False, units='frames')
        onset_times = librosa.frames_to_time(onset_frames, sr=sr)
        # ensure we include start and end as boundaries
        boundaries = np.concatenate(([0.0], onset_times, [len(chunk) / float(sr)]))

        times, frequencies, confidences, activation = crepe.predict(chunk, sr, viterbi=True)

        # For each segment between boundaries, compute median pitch (weighted by confidence)
        for seg_idx in range(len(boundaries) - 1):
            a = boundaries[seg_idx]
            b = boundaries[seg_idx + 1]
            # find indices in crepe times
            mask = (times >= a) & (times < b)
            freqs_seg = frequencies[mask]
            conf_seg = confidences[mask]
            t_seg = times[mask]
            if len(freqs_seg) == 0:
                continue
            # take median of frequencies weighted by confidence
            valid = np.isfinite(freqs_seg) & (freqs_seg > 0)
            if not np.any(valid):
                continue
            freqs_valid = freqs_seg[valid]
            conf_valid = conf_seg[valid]
            # weighted average in log domain (so not biased by octave leaps)
            logf = np.log(freqs_valid)
            w = conf_valid + 1e-6
            mean_logf = np.sum(logf * w) / np.sum(w)
            freq_est = float(np.exp(mean_logf))

            # convert to cents relative to ref (10 Hz), then fold and compute cents from tonic
            cents_abs = float(hz_to_cents(np.array([freq_est]), ref_hz=10.0)[0])
            cents_pc = fold_into_octave_cents(np.array([cents_abs - tonic_offset_cents]))[0]
            # cents distance from tonic (0..1200)
            cents_from_tonic = cents_pc
            swara_name, distance_to_target = cents_to_swara(cents_from_tonic)

            result = {
                'chunk': i,
                'segment_index': seg_idx,
                'segment_start_s': float(start_seconds + a),
                'segment_end_s': float(start_seconds + b),
                'freq_hz': freq_est,
                'cents_from_tonic': cents_from_tonic,
                'swara': swara_name,
                'distance_to_target_cents': distance_to_target,
                'confidence_mean': float(np.mean(conf_valid))
            }
            results.append(result)

    # output
    if output_csv is not None:
        keys = ['chunk','segment_index','segment_start_s','segment_end_s','freq_hz','cents_from_tonic','swara','distance_to_target_cents','confidence_mean']
        with open(output_csv, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            for r in results:
                writer.writerow(r)

    return {
        'results': results,
        'tonic_offset_cents': tonic_offset_cents
    }


# ---- CLI ----
if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Swara predictor from audio using CREPE')
    parser.add_argument('--input', '-i', required=True, help='Path to input audio (wav, flac, etc.)')
    parser.add_argument('--chunk', '-c', type=int, default=10, help='Chunk length in seconds (default 10)')
    parser.add_argument('--sr', type=int, default=22050, help='Target sampling rate for processing')
    parser.add_argument('--tonic', type=float, default=None, help='Optional tonic frequency (Hz). If omitted, estimated automatically.')
    parser.add_argument('--out', type=str, default='swara_output.csv', help='Output CSV path')
    args = parser.parse_args()

    assert os.path.exists(args.input), 'Input file not found'

    print(f'Processing {args.input} (chunk {args.chunk}s) ...')
    out = process_file(args.input, chunk_len_s=args.chunk, sr=args.sr, tonic_provided_hz=args.tonic, output_csv=args.out)
    print('\nEstimated tonic offset (cents inside octave):', out['tonic_offset_cents'])
    print('Results written to', args.out)
    print('\nTop 10 predicted segments:')
    for r in out['results'][:10]:
        print(f"chunk {r['chunk']} seg {r['segment_index']} {r['segment_start_s']:.2f}-{r['segment_end_s']:.2f}s: {r['swara']} ({r['freq_hz']:.1f} Hz, {r['cents_from_tonic']:.1f} cents from Sa), conf={r['confidence_mean']:.2f}")
