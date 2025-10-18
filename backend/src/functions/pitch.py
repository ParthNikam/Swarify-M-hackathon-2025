import librosa
from matplotlib import pyplot as plt
import numpy as np
import io

def create_pitch_curve(file_path) -> io.BytesIO:
    """
    Generates a pitch curve image from an audio file using librosa.pyin.
    
    Returns:
        BytesIO buffer containing the PNG image of the pitch curve.
    """
    y, sr = librosa.load(file_path, sr=None)

    # Extract pitch using pyin
    f0, voiced_flag, voiced_probs = librosa.pyin(y, fmin=librosa.note_to_hz('C2'),
                                                 fmax=librosa.note_to_hz('C7'))

    # Replace unvoiced frames with NaN for plotting
    f0_plot = np.where(voiced_flag, f0, np.nan)

    # Generate time axis
    times = librosa.times_like(f0, sr=sr)

    # Plot pitch curve
    fig = plt.figure(figsize=(10, 4))
    plt.plot(times, f0_plot, color='m')
    plt.xlabel("Time (s)")
    plt.ylabel("Frequency (Hz)")
    plt.grid(True)
    plt.tight_layout()

    # Save figure to BytesIO buffer
    buf = io.BytesIO()
    plt.savefig(buf, format='png', bbox_inches='tight', pad_inches=0)
    plt.close(fig)
    buf.seek(0)

    return buf
