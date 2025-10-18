from typing import *

import json
import math
import os

import librosa
import soundfile as sf
from tqdm import tqdm

class Data:
    file: str
    ctonic: float
    mphrases_manual: List[Tuple[int, str]]
    tempo_manual: List[Tuple[int, int, int]]
    regions: List

    def as_json(self):
        obj = {}

        obj["file"] = self.file
        obj["tempo"] = {
            "bpm": self.tempo_manual[0],
            "duration_per_cycle": self.tempo_manual[1],
            "beats_per_cycle": self.tempo_manual[2],
            "sub_beats": self.tempo_manual[3],
        }

        obj["ctonic"] = self.ctonic

        obj["phrases"] = [
            {"start_time": start, "phrase": phrase}
            for start, phrase in self.mphrases_manual
        ]

        obj["meta"] = self.meta

        return json.dumps(obj, indent=4, sort_keys=True)


def parse_tempo(file):
    file = [x.strip() for x in file[0].split(",")]
    return (float(file[1]), float(file[2]), float(file[3]), float(file[4]))


def parse_ctonic(file):
    return float(file[0])


def parse_phrase(file):
    phrases = []

    for line in file:
        vals = [x.strip() for x in line.split("\t")]
        phrases.append((float(vals[0]), vals[-1]))

    return phrases


def load_raw(data_dir):
    fn_map = {
        "ctonic": parse_ctonic,
        "mphrases-manual": parse_phrase,
        "tempo-manual": parse_tempo,
    }

    data = Data()

    count = 0

    for file in os.listdir(data_dir):
        count += 1

        file_ext = file.split(".")[-1]
        
        if file_ext in ["mp3", "wav"]:
            data.file = f"{data_dir}/{file}"
            continue

        if file_ext == "json":
            f = open(f"{data_dir}/{file}")
            data.meta = json.loads("\n".join(f.readlines()))
            f.close()
            continue

        file_type = file.split(".")[-2]
        fn_to_call = fn_map.get(file_type, None)

        if not fn_to_call:
            count -= 1
            continue

        f = open(f"{data_dir}/{file}", "r")
        data.__setattr__(file_type.replace("-", "_"), fn_to_call(f.readlines()))
        f.close()

    if not hasattr(data, "mphrases_manual"):
        return None
    
    if count < 3 or len(data.mphrases_manual) < 1:
        return None
    
    return data


def populate_regions(data, output_dir="segments", max_duration=10.0):
    # os.makedirs(output_dir, exist_ok=True)

    y, sr = librosa.load(data.file, sr=None)
    extents = []

    for k in range(len(data.mphrases_manual)):
        start_time, phrase = data.mphrases_manual[k]

        if k == len(data.mphrases_manual) - 1:
            end_time = min(len(y) / sr, start_time + 10)
        else:
            next_start = data.mphrases_manual[k + 1][0]
            end_time = min(next_start, start_time + max_duration)

        start_sample = int(start_time * sr)
        end_sample = int(end_time * sr)

        segment = y[start_sample:end_sample]
        extents.append((segment, sr, phrase))

    data.regions = extents

    # sf.write(out_file, segment, sr)


def write_to_disk(data, i):
    out_dir = "sarega-cleaned"

    data_dir = f"{out_dir}/{i}"
    os.mkdir(data_dir)
    os.mkdir(f"{data_dir}/segments")

    json_data = data.as_json()

    f = open(f"{data_dir}/data.json", "w")
    f.write(json_data)
    f.close()

    for k, region in enumerate(data.regions):
        sf.write(f"{data_dir}/segments/{k}.wav", region[0], region[1])


def main():
    raw = "sarega-raw"
    raw_start = 42
    raw_end = 197
    
    for i in tqdm(range(raw_start, raw_end)):
        data = load_raw(f"{raw}/{i}")
        if not data:
            continue
        populate_regions(data)
        write_to_disk(data, i)


if __name__ == "__main__":
    main()
