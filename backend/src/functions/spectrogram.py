import librosa
from matplotlib import pyplot as plt
import numpy as np
import io
from PIL import Image
# from pathlib import Path

def create_spectrogram(file_path) -> Image.Image:
    y, sr = librosa.load(file_path, sr=None)

    S = librosa.feature.melspectrogram(y=y, sr=sr, n_mels=128)
    S_dB = librosa.power_to_db(S, ref=np.max)

    fig = plt.figure(figsize=(10, 4))
    plt.axis('off')
    librosa.display.specshow(S_dB, sr=sr, x_axis='time', y_axis='mel')
    plt.colorbar(format='%+2.0f dB')
    
    plt.tight_layout()

    buf = io.BytesIO()
    plt.savefig(buf, format='png', bbox_inches='tight', pad_inches=0)
    plt.close(fig) 
    buf.seek(0)

    return buf