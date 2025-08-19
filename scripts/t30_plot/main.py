import json
import argparse
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

def main(input_params):
    # Frequences
    frequences = [125, 250, 500, 1000, 2000, 4000, 8000]

    #Function Name
    function_name = input_params.get("function_name", "T30")

    #T30 - values
    t30_values = [
        input_params.get("t30_125", 0.0),
        input_params.get("t30_250", 0.0),
        input_params.get("t30_500", 0.0),
        input_params.get("t30_1000", 0.0),
        input_params.get("t30_2000", 0.0),
        input_params.get("t30_4000", 0.0),
        input_params.get("t30_8000", 0.0)
    ]

    #Check error-bars
    add_error_bars = input_params.get("add_error_bars", False)
    if add_error_bars:
        err_values = [
            input_params.get("err_125", 0.0),
            input_params.get("err_250", 0.0),
            input_params.get("err_500", 0.0),
            input_params.get("err_1000", 0.0),
            input_params.get("err_2000", 0.0),
            input_params.get("err_4000", 0.0),
            input_params.get("err_8000", 0.0)
        ]
    else:
        err_values = None

    #Plotting
    plt.figure(figsize=(8, 5))

    if err_values:
        plt.errorbar(frequences, t30_values, yerr=err_values, fmt='o-', capsize=4, label=function_name)
    else:
        plt.plot(frequences, t30_values, "o-", label=function_name)

    #Log_scale X
    plt.xscale("log")
    ax = plt.gca()
    ax.set_xticks(frequences)
    ax.get_xaxis().set_major_formatter(ticker.ScalarFormatter())
    ax.xaxis.set_minor_locator(ticker.NullLocator())
    
    #Grid & Labels
    plt.xlabel("Frequency (Hz)", fontsize=12)
    plt.ylabel("T30 (s)", fontsize=12)
    plt.grid(True, which="both", linestyle="--", linewidth=0.5)
    plt.legend(loc='upper right')

    plt.tight_layout()
    plt.show()
    
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input_json", required=True)
    args = parser.parse_args()

    with open(args.input_json, "r") as f:
        params = json.load(f)

    main(params)