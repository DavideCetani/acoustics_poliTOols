#!/bin/bash
# Create a virtual environment and install dependencies
chmod +x setup_env.sh
python3 -m venv env
source env/bin/activate
pip install -r requirements.txt
echo "Environment setup complete."
