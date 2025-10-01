#!/bin/bash
# Setup script for Selenium Web Crawler

echo "Setting up Selenium Web Crawler..."

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed. Please install Python 3.7 or higher."
    exit 1
fi

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "Installing requirements..."
pip install -r requirements.txt

echo "Setup complete!"
echo ""
echo "To activate the virtual environment, run:"
echo "source venv/bin/activate"
echo ""
echo "To run the crawler, use:"
echo "python crawler.py <URL> --max-pages <NUMBER> --delay <SECONDS>"
echo ""
echo "Example:"
echo "python crawler.py https://example.com --max-pages 5 --delay 1.0"