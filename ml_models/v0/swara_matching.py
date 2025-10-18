
import os
import numpy as np
import scipy.signal
import librosa
import librosa.display
import matplotlib.pyplot as plt
import soundfile as sf
try:
    import aubio
except ImportError:
    print("Warning: aubio not available. Some functions will not work.")
    aubio = None



import warnings
warnings.filterwarnings("ignore", message="PySoundFile failed. Trying audioread instead.")

# -------- Raag Database --------
RAAG_DB = {
    "Yaman": {
        "aroha": ["Sa","Re","Ga","Ma(tivra)","Pa","Dha","Ni","Sa'"],
        "avroha": ["Sa'","Ni","Dha","Pa","Ma(tivra)","Ga","Re","Sa"],
        "vadi": "Ga",
        "samvadi": "Ni"
    },
    "Bhairav": {
        "aroha": ["Sa","Re(komal)","Ga","Ma","Pa","Dha(komal)","Ni","Sa'"],
        "avroha": ["Sa'","Ni","Dha(komal)","Pa","Ma","Ga","Re(komal)","Sa"],
        "vadi": "Dha(komal)",
        "samvadi": "Re(komal)"
    },
    "Bhairavi": {
        "aroha": ["Sa","Re(komal)","Ga(komal)","Ma","Pa","Dha(komal)","Ni(komal)","Sa'"],
        "avroha": ["Sa'","Ni(komal)","Dha(komal)","Pa","Ma","Ga(komal)","Re(komal)","Sa"],
        "vadi": "Dha(komal)",
        "samvadi": "Ga(komal)"
    },
    "Desh": {
        "aroha": ["Sa","Re","Ma(tivra)","Pa","Ni","Sa'"],
        "avroha": ["Sa'","Ni","Pa","Ma(tivra)","Re","Sa"],
        "vadi": "Re",
        "samvadi": "Pa"
    }
}


# -------- Raag detection --------
def detect_raag(swara_sequence, raag_db=RAAG_DB):
    raag_scores = {}
    for raag_name, info in raag_db.items():
        score = 0
        swaras_set = set(info["aroha"] + info["avroha"])
        match_count = sum(1 for s in swara_sequence if s in swaras_set)
        score += match_count
        if info["vadi"] in swara_sequence:
            score += 2
        if info["samvadi"] in swara_sequence:
            score += 1
        aroha_indices = [swara_sequence.index(s) for s in info["aroha"] if s in swara_sequence]
        if aroha_indices == sorted(aroha_indices):
            score += 1
        raag_scores[raag_name] = score
    ranked_raag = sorted(raag_scores.items(), key=lambda x: x[1], reverse=True)
    return ranked_raag[:3]



# --------------------------
# Frequency Mapping Function
# --------------------------
def get_swara_frequencies(base_sa=240.0):
    """Return a dictionary of swaras with frequencies based on base Sa."""
    ratios = {
        "Sa": 1.0,
        "Re": 9/8,
        "Ga": 5/4,
        "Ma": 4/3,
        "Pa": 3/2,
        "Dha": 5/3,
        "Ni": 15/8,
        "Sa'": 2.0  # upper Sa
    }
    return {swara: base_sa * ratio for swara, ratio in ratios.items()}


def map_frequency_to_swara(freq, base_sa=240.0):
    """Map a frequency to the nearest swara."""
    if freq <= 0:
        return None
    swaras = get_swara_frequencies(base_sa)
    # Find nearest swara by absolute difference
    closest = min(swaras, key=lambda s: abs(swaras[s] - freq))
    return closest


# --------------------------
# Pitch Extraction with Librosa
# --------------------------
def extract_swaras_from_audio(audio_file, base_sa=240.0):
    # y: nupmy ndarray of time series 
    # sr: sampling rate of audio per second in Hz
    y, sr = sf.read(audio_file, dtype='float32', always_2d=False)
    if y.ndim == 2:  # stereo → mono
        y = y.mean(axis=1)

    # Extract pitches using librosa.pyin (better than librosa.pitch)
    pitches, magnitudes = librosa.piptrack(y=y, sr=sr)

    swara_sequence = []
    for i in range(pitches.shape[1]):
        pitch = pitches[:, i]
        freq = pitch[pitch > 0]
        if len(freq) > 0:
            note = map_frequency_to_swara(np.median(freq), base_sa)
            if note:
                swara_sequence.append(note)

    return swara_sequence


def realtime_pitch_to_swara(audio_file, base_sa=240.0):
    win_s = 4096
    hop_s = 512
    samplerate = 0

    pitch_o = aubio.pitch("yin", win_s, hop_s, samplerate)
    pitch_o.set_unit("Hz")
    pitch_o.set_silence(-40)

    f = sf.SoundFile(audio_file)
    swaras = []

    for block in f.blocks(blocksize=hop_s):
        samples = np.array(block, dtype=np.float32)
        freq = pitch_o(samples)[0]
        if freq > 0:
            swara = map_frequency_to_swara(freq, base_sa)
            if swara:
                swaras.append(swara)
    return swaras



# --------------------------
# if __name__ == "__main__":
#     audio_file = "./audio_files/ni.wav"  # replace with your test audio
    # notes = realtime_pitch_to_swara(audio_file, base_sa=240.0)
    # print("Extracted Swaras:")
    # print(" ".join(notes))



def kalman_filter_1d(z):
    n_iter = len(z)
    if n_iter == 0:
        return np.array([])
        
    sz = (n_iter,)
    R = 50 
    Q = 1e-5

    xhat = np.zeros(sz)     
    P = np.zeros(sz)       
    xhatminus = np.zeros(sz)
    Pminus = np.zeros(sz)   
    K = np.zeros(sz) 

    xhat[0] = z[0]
    P[0] = 1.0

    for k in range(1, n_iter):
        xhatminus[k] = xhat[k-1]
        Pminus[k] = P[k-1] + Q

        K[k] = Pminus[k] / (Pminus[k] + R)
        xhat[k] = xhatminus[k] + K[k] * (z[k] - xhatminus[k])
        P[k] = (1 - K[k]) * Pminus[k]

    return xhat


def generate_spectrogram(file_path, output_image_name):
    try:
        y, sr = librosa.load(file_path)

        D_original = librosa.stft(y)
        S_db_original = librosa.amplitude_to_db(np.abs(D_original), ref=np.max)

        magnitude_spectrogram = np.abs(D_original)
        smoothed_magnitude = np.zeros_like(magnitude_spectrogram)

        segment_length = 50 
        num_frames = magnitude_spectrogram.shape[1]
        num_freq_bins = magnitude_spectrogram.shape[0]

        for start_frame in range(0, num_frames, segment_length):
            end_frame = min(start_frame + segment_length, num_frames)
            segment = magnitude_spectrogram[:, start_frame:end_frame]
            
            smoothed_segment = np.zeros_like(segment)
            
            for i in range(num_freq_bins):
                smoothed_segment[i, :] = kalman_filter_1d(segment[i, :])
                
            smoothed_magnitude[:, start_frame:end_frame] = smoothed_segment
            
        S_db_kalman = librosa.amplitude_to_db(smoothed_magnitude, ref=np.max)

        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10), sharex=True)
        
        img1 = librosa.display.specshow(S_db_original, sr=sr, x_axis='time', y_axis='log', ax=ax1)
        ax1.set_title('Original Spectrogram', fontsize=16)
        ax1.set_ylabel('Frequency (Hz)', fontsize=12)
        fig.colorbar(img1, ax=ax1, format='%+2.0f dB', label='Intensity (dB)')

        img2 = librosa.display.specshow(S_db_kalman, sr=sr, x_axis='time', y_axis='log', ax=ax2)
        ax2.set_title('Spectrogram with Time-Segmented Kalman Filter', fontsize=16)
        ax2.set_xlabel('Time (seconds)', fontsize=12)
        ax2.set_ylabel('Frequency (Hz)', fontsize=12)
        fig.colorbar(img2, ax=ax2, format='%+2.0f dB', label='Intensity (dB)')
        
        plt.tight_layout()

        plt.savefig(output_image_name)
        
    except Exception as e:
        print(f"An error occurred during processing: {e}")


if __name__ == '__main__':
    AUDIO_FILE = './audio_files/song.wav'
    OUTPUT_IMAGE = 'spectrogram_comparison_kalman_segmented.png'
    
    generate_spectrogram(AUDIO_FILE, OUTPUT_IMAGE)

