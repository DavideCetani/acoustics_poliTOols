import json
import numpy as np
import matplotlib.pyplot as plt
import soundfile as sf  
from pathlib import Path
import argparse

def read_audio(file_path):
    ext = file_path.suffix.lower()
    if ext in ['.wav', '.aiff', '.aif']:
        data, samplerate = sf.read(file_path)
        return data, samplerate
    else:
        raise ValueError(f"Unsupported format: {ext}")

def normalize_audio(data):
    max_val = np.max(np.abs(data))
    if max_val > 0:
        return data / max_val
    return data

def main(input_params):
    from pathlib import Path
    audio_path = Path(input_params.get("audio_file"))
    if not audio_path.exists():
        print(f"Audio file not found: {audio_path}")
        return

    try:
        data, sr = read_audio(audio_path)
    except Exception as e:
        print(f"Error reading audio file: {e}")
        return

    data = normalize_audio(data)

    duration = len(data) / sr
    print(f"File: {audio_path.name}")
    print(f"Samples: {len(data)}")
    print(f"Sampling rate: {sr} Hz")
    print(f"Duration: {duration:.2f} seconds")

    # Plot normalized signal
    t = np.linspace(0, duration, len(data))
    plt.figure(figsize=(10, 4))
    plt.plot(t, data, label="Normalized Signal")
    plt.xlabel("Time [s]")
    plt.ylabel("Amplitude")
    plt.title("Normalized Audio Signal")
    plt.grid(True)
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input_json", required=True)
    args = parser.parse_args()

    with open(args.input_json, "r") as f:
        params = json.load(f)

    main(params)
