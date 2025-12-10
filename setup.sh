#!/bin/bash

# Setup script for AI Resume Screener
echo "Setting up AI-Powered Resume Screener..."

# Create virtual environment
echo "Creating virtual environment..."
python -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Create necessary directories
echo "Creating directories..."
mkdir -p data/{raw,processed,uploads}
mkdir -p models/{saved_models,production}
mkdir -p logs
mkdir -p notebooks

# Copy environment file
echo "Setting up environment variables..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "Created .env file. Please update with your configurations."
else
    echo ".env file already exists."
fi

# Initialize DVC
echo "Initializing DVC..."
dvc init --no-scm || echo "DVC already initialized"

# Initialize git
echo "Initializing git..."
git init || echo "Git already initialized"

echo ""
echo "Setup completed!"
echo ""
echo "Next steps:"
echo "1. Update .env file with your GCS credentials"
echo "2. Run: python example.py (to train a sample model)"
echo "3. Run: python api/app.py (to start the API)"
echo "4. Run: docker-compose up (to start all services)"
echo ""
echo "For more information, see README.md"
