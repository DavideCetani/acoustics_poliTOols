import json
import sys
import numpy as np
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

def apply_gain(data, gain_db):
    """Applica un guadagno (in dB) ai samples audio"""
    factor = 10 ** (gain_db / 20.0)  # formula per convertire dB in fattore lineare
    return data * factor

def main(input_params):

    # data acquisition
    audio_path = Path(input_params.get("audio_file"))
    gain_db = float(input_params.get("gain_db", 0))
    output_dir = Path(input_params.get("output_path") or "")

    if not audio_path.exists():
        print(f"Audio file not found: {audio_path}")
        return 1

    # If output_dir not provided, use audio file parent
    if not output_dir:
        output_dir = audio_path.parent

    # Create output directory if it doesn't exist
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
    except Exception as e:
        print(f"Unable to create or access output directory {output_dir}: {e}")
        return 2

    # read
    try:
        data, sr = read_audio(audio_path)
    except Exception as e:
        print(f"Error reading audio file: {e}")
        return

    # gain
    processed_data = apply_gain(data, gain_db)

    # clipping check
    max_val = np.max(np.abs(processed_data))
    if max_val > 1.0:
        print("WARNING: the processed audio file is clipping.")

    # New file naming
    suffix = f"_{gain_db:+.1f}dB"
    output_filename = audio_path.stem + suffix + audio_path.suffix
    output_path = output_dir / output_filename

    # saving
    try:
        sf.write(output_path, processed_data, sr)
        print(f"File salvato in: {output_path}")
        return 0
    except Exception as e:
        print(f"Errore nel salvataggio: {e}")
        return 3

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input_json", required=True)
    args = parser.parse_args()

    with open(args.input_json, "r") as f:
        params = json.load(f)

    exit_code = main(params)
    # Ensure a proper exit code for subprocess
    try:
        sys.exit(exit_code if isinstance(exit_code, int) else 0)
    except Exception:
        sys.exit(0)
