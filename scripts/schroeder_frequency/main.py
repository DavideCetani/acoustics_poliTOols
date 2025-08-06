import argparse
import json
import math

def main(input_params):
    reverb_time = input_params.get("reverb_time", 1.0)
    volume = input_params.get("volume", 50.0)

    schroeder_frequency = 2000 * math.sqrt(reverb_time/ volume)
    print(f"Schroeder Frequency: {schroeder_frequency:.2f} Hz")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input_json", required=True)
    args = parser.parse_args()

    with open(args.input_json, "r") as f:
        params = json.load(f)

    main(params)