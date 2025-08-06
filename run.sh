#!/bin/bash

# BC Traffic Analysis Pipeline Runner
# Runs the complete three-step pipeline and saves results to output/
# Uses data/sample_for_repo if available, otherwise generates samples from data/BC

set -e

echo "=== BC Traffic Analysis Pipeline Test ==="

# Create test directory
mkdir -p output
cd output

# Check if we have sample data or original BC data
if [[ -d "../data/sample_for_repo" ]]; then
    echo "Step 1: Using existing sample data..."
    cp -r ../data/sample_for_repo sample_raw
    echo "Sample data copied from data/sample_for_repo"
elif [[ -d "../data/BC" ]]; then
    echo "Step 1: Generating sample raw data from original BC data..."
    mkdir -p sample_raw  # Ensure sample directory exists
    python ../generate_sample_data.py ../data/BC sample_raw 500
else
    echo "Error: No data source found. Need either data/sample_for_repo or data/BC"
    exit 1
fi

echo "Step 2: Processing sample data..."
mkdir -p processed  # Ensure processed directory exists
python ../bc_data.py sample_raw processed

echo "Step 3: Running analysis..."
mkdir -p results  # Ensure results directory exists
python ../bc_analysis.py processed results

echo "=== Pipeline test completed! ==="
echo "Generated files:"
find . -name "*.csv" -o -name "*.png" | sort
echo ""
echo "Results saved in output/ directory"
