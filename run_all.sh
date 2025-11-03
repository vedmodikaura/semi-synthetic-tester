#!/bin/bash
set -e

echo "====================================================================="
echo "DISSERTATION REPLICATION PIPELINE"
echo "====================================================================="

# Create directories
mkdir -p data results figures

# Install dependencies
echo -e "\n[1/5] Installing dependencies..."
pip install -q -r requirements.txt

# Download data
echo -e "\n[2/5] Downloading real network datasets..."
python 01_download_data.py

# Extract networks
echo -e "\n[3/5] Extracting ego-networks..."
python 02_extract_networks.py

# Run simulations
echo -e "\n[4/5] Running simulations (this takes ~5 minutes)..."
python 03_run_simulations.py

# Analyze results
echo -e "\n[5/5] Analyzing results and generating figures..."
python 04_analyze_results.py

echo -e "\n====================================================================="
echo "COMPLETE - Results in ./results/, Figures in ./figures/"
echo "====================================================================="
