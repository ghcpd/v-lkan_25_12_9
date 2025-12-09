#!/bin/bash
# Setup script for the annotation conflict resolution system

echo "Setting up the environment..."

# Install Python dependencies
if [ -f requirements.txt ]; then
    pip install -r requirements.txt
else
    echo "requirements.txt not found."
fi

echo "Setup complete."