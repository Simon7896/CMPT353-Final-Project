# Sample Data for BC Traffic Analysis

This directory contains sample datasets extracted from the original BC traffic and driver license data for repository inclusion and testing purposes.

## Files

- **Traffic_Collisions_LowerMainland.csv** - Sample of 1,000 collision records from Lower Mainland municipalities (2020-2024)
- **2020-2024 - Active DL Count_Full Data_data.csv** - Sample of 1,000 driver license records per year

## Purpose

These sample files enable:
- Testing the analysis pipeline without requiring access to the full datasets
- Demonstrating the data structure and format
- Providing reproducible examples for development and debugging
- Repository inclusion (small size suitable for git)

## Usage

These sample files work with the BC analysis pipeline:

```bash
# Process the sample data
python bc_data.py data/sample_for_repo processed_sample

# Run analysis on processed data
python bc_analysis.py processed_sample results
```

## Data Source

Generated from original BC ICBC datasets using:
```bash
python generate_sample_data.py data/BC data/sample_for_repo 1000
```

## Note

This represents a small subset of the original data and should only be used for testing, development, and demonstration purposes. 
For full analysis, download and use the complete datasets. 
