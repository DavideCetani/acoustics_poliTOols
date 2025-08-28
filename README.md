# Acoustics Poli Tools

## Overview

This project provides a framework for running and managing scripts with a graphical user interface. Users can create their own scripts and integrate them into the application by following a simple structure.

## How to Create a Script

To add a new script to the application, follow these steps:

### 1. Create a Folder

- Create a new folder inside the `scripts` directory.
- Name the folder according to your script's purpose (e.g., `wave_visualizer`, `math_operations`).

### 2. Add a `main.py`

- Inside the folder, create a `main.py` file.
- This file should contain the logic for your script.
- Ensure the script accepts input parameters via a JSON file passed as an argument.

#### Template:

```python
import json
import argparse

def main(input_params):
    # Your script logic here
    print("Script executed with parameters:", input_params)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input_json", required=True)
    args = parser.parse_args()

    with open(args.input_json, "r") as f:
        params = json.load(f)

    main(params)
```

### 3. Add a `config.json`

- Create a `config.json` file in the same folder.
- This file defines the inputs required by your script.

#### Example:

```json
{
  "inputs": [
    {
      "name": "number1",
      "label": "First Number",
      "type": "float",
      "default": 0,
      "decimals": 2
    },
    {
      "name": "number2",
      "label": "Second Number",
      "type": "float",
      "default": 0,
      "decimals": 2
    }
  ]
}
```

- In the `main.py`, use the `input_params` dictionary to access these values:

```python
number1 = input_params.get("number1", 0)
number2 = input_params.get("number2", 0)
print(f"Sum: {number1 + number2}")
```

### 4. Add a `README.md`

- Create a `README.md` file in the folder.
- Include a description of your script, its purpose, and usage instructions.

#### Example `README.md`:

```markdown
# Math Operations

## Description

This script performs basic mathematical operations such as addition and multiplication on two numbers provided as input.

## Configuration

The script uses a `config.json` file to define the inputs:
- `number1`: The first number (float).
- `number2`: The second number (float).

## Usage

1. Place the script in the `scripts/math_operations` directory.
2. Ensure the `config.json` file is properly configured.
3. Run the script using the project runner application.
```

### 5. Test Your Script

- Run the application and ensure your script appears in the project list.
- Verify that the inputs are correctly displayed and the script executes as expected.

## Naming Standards

To ensure consistency and avoid issues, follow these naming standards when creating files, folders, and variables:

### Folder Names

- Use lowercase letters.
- Separate words with underscores (`_`) instead of spaces.
- Avoid special characters.
- Example: `wave_visualizer`, `math_operations`.

### File Names

- Use lowercase letters.
- Separate words with underscores (`_`) instead of spaces.
- Use descriptive names that reflect the file's purpose.
- Example: `main.py`, `config.json`, `README.md`.

### Variable Names

- Use snake_case for variable names.
- Start with a lowercase letter.
- Use descriptive names that reflect the variable's purpose.
- Example: `number1`, `input_params`, `project_list`.

### General Guidelines

- Avoid spaces and special characters in names.
- Use consistent naming conventions across all files and folders.
- Ensure names are descriptive and easy to understand.

## Notes

- The `config.json` file supports various input types: `text`, `int`, `float`, `bool`, and `file`.
- For `float` inputs, you can specify the number of decimal places using the `decimals` field.
- Ensure your script handles errors gracefully and provides meaningful output.
- If you use libraries that are not listed in `requirements.txt` and install them with `pip`, make sure to add these libraries to `requirements.txt`.

## Setup Instructions

### Windows
1. Double-click `setup_env.bat` to create the virtual environment and install dependencies.

### macOS/Linux
1. Open the Terminal.
2. Navigate to the project directory.
3. Run the command:
   ```bash
   bash ./setup_env.sh
   ```

## Run Instructions

### Windows
- To run the main app, double-click `run_app.bat`.
- To run the Git Manager, double-click `run_git_manager.bat`.

### macOS/Linux
- To run the main app, open the Terminal and execute:
   ```bash
   bash ./run_app.sh
   ```
- To run the Git Manager, open the Terminal and execute:
   ```bash
   bash ./run_git_manager.sh
   ```
