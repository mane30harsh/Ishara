#!/bin/bash
# Quick start script for Ishara

echo "Starting Ishara..."
echo "===================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip3 install -q -r requirements.txt

# Run validation
echo ""
echo "Validating datasets..."
python3 scripts/validate_dataset.py

# Start the app
echo ""
echo "Starting Flask application..."
echo "Open your browser to: http://127.0.0.1:5000"
echo ""
python3 -m ishara.app
