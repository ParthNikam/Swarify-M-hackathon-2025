from reportlab.lib.pagesizes import landscape, A4
from reportlab.pdfgen import canvas
import matplotlib.pyplot as plt
import numpy as np
import json
from pathlib import Path

data = {
    "time" : [1, 2, 3, 4, 5, 6, 7, 8],
    "pitch": [140, 232.2, 492.1, 482.3, 235.3, 126, 117, 238],
    "swara": "Sa",
    "gamaka_asc": [120, 140, 150, 102, 249, 203, 392, 192],
    "gamaka_desc": [192, 392, 203, 249, 102, 150, 140, 120],
    "gamaka_osc": [120, 140, 150, 102, 249, 203, 392, 192],
    "tonic": 125.3,
}

# json_file: str, 
def create_swaragram_pdf(output_pdf: str):
    # with open(json_file) as f:
    #     data = json.load(f)
    
    time = np.array(data['time'])
    pitch = np.array(data['pitch'])
    swara = data['swara']
    gamaka_asc = np.array([v if v is not None else np.nan for v in data['gamaka_asc']])
    gamaka_desc = np.array([v if v is not None else np.nan for v in data['gamaka_desc']])
    gamaka_osc = np.array([v if v is not None else np.nan for v in data['gamaka_osc']])
    tonic = data.get('tonic', 0)

    # Plot
    plt.figure(figsize=(16,4))
    plt.plot(time, pitch, label="Pitch (Hz)", color="blue")
    plt.scatter(time, [tonic]*len(time), label="Tonic", color="black", s=5)
    plt.plot(time, gamaka_asc, label="Gamaka Asc", color="green", linestyle="--")
    plt.plot(time, gamaka_desc, label="Gamaka Desc", color="orange", linestyle="--")
    plt.plot(time, gamaka_osc, label="Gamaka Osc", color="purple", linestyle=":")
    plt.title("Swaragram with Gamakas")
    plt.xlabel("Time (s)")
    plt.ylabel("Frequency (Hz)")
    plt.legend()
    plt.tight_layout()

    # Save PNG temporary
    temp_png = Path(output_pdf).with_suffix(".png")
    plt.savefig(temp_png)
    plt.close()

    # Generate PDF
    c = canvas.Canvas(output_pdf, pagesize=landscape(A4))
    width, height = landscape(A4)
    c.drawString(30, height-40, f"Swaragram PDF - Tonic: {tonic:.2f} Hz")
    c.drawImage(str(temp_png), 30, 50, width=width-60, height=height-100)
    c.showPage()
    c.save()
    return output_pdf


create_swaragram_pdf("./output.pdf")