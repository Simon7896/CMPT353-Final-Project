#!/usr/bin/env python3
"""
Generate sample datasets from the original BC raw traffic data for repository inclusion.
This script creates samples of the raw datasets that can then be processed by bc_data.py

Usage:
    python generate_sample_data.py <input_dir> <output_dir> [sample_size]
    
Example:
    python generate_sample_data.py data/BC sample_data 10000
"""

import pandas as pd
import numpy as np
import os
import sys
import glob
import argparse

def sample_dataset(input_file, output_file, sample_size=10000, random_seed=42):
    """
    Create a representative sample of a dataset.
    
    Args:
        input_file (str): Path to the original dataset
        output_file (str): Path for the sample dataset
        sample_size (int): Number of rows to sample
        random_seed (int): Random seed for reproducibility
    """
    try:
        # Read the original dataset
        print(f"Reading {input_file}...")
        df = pd.read_csv(input_file)
        print(f"Original dataset shape: {df.shape}")
        
        # Set random seed for reproducibility
        np.random.seed(random_seed)
        
        # Sample the data
        if len(df) <= sample_size:
            # If dataset is already small, keep it all
            sample_df = df.copy()
            print(f"Dataset is small ({len(df)} rows), keeping all data")
        else:
            # Sample randomly but ensure we get representative data
            sample_df = df.sample(n=sample_size, random_state=random_seed)
            print(f"Sampled {sample_size} rows from {len(df)} total rows")
        
        # Sort by first column to make it more readable (if it exists)
        if len(sample_df.columns) > 0:
            try:
                sample_df = sample_df.sort_values(sample_df.columns[0])
            except:
                # If sorting fails, just keep the data as is
                pass
        
        # Create output directory if it doesn't exist
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        # Save the sample
        sample_df.to_csv(output_file, index=False)
        print(f"Sample saved to {output_file}")
        print(f"Sample shape: {sample_df.shape}")
        
        # Show first few rows
        print("\nFirst few rows of sample:")
        print(sample_df.head())
        print()
        
        return True
        
    except Exception as e:
        print(f"Error processing {input_file}: {e}")
        return False

def main():
    """Generate sample datasets for BC analysis pipeline from raw data."""
    
    # Set up argument parser
    parser = argparse.ArgumentParser(
        description="Generate sample datasets from BC raw traffic collision and driver data for repository inclusion.",
        epilog="""
Examples:
  %(prog)s data/BC sample_data                    # Use default sample size (10000 for collision, 5000 for drivers)
  %(prog)s data/BC sample_data 5000               # Use custom sample size for all files
  %(prog)s data/BC sample_data --collision-size 15000 --driver-size 3000  # Different sizes for each file type

This script creates samples of the raw data files that can then be processed by bc_data.py:
  - Traffic_Collisions_LowerMainland.csv (raw collision records)
  - *Active DL Count*.csv files (raw driver license data by year)

Workflow:
  1. generate_sample_data.py data/BC sample_data 5000
  2. python bc_data.py sample_data processed_data
  3. python bc_analysis.py processed_data results
        """,
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        'input_dir',
        help='Directory containing raw BC data files (Traffic_Collisions_LowerMainland.csv, *Active DL Count*.csv)'
    )
    
    parser.add_argument(
        'output_dir',
        help='Directory where sample files will be saved'
    )
    
    parser.add_argument(
        'sample_size',
        nargs='?',
        type=int,
        help='Number of records to sample for all files (default: 10000 for collisions, 5000 per driver file)'
    )
    
    parser.add_argument(
        '--collision-size',
        type=int,
        help='Specific sample size for collision data (overrides sample_size)'
    )
    
    parser.add_argument(
        '--driver-size', 
        type=int,
        help='Specific sample size for each driver data file (overrides sample_size)'
    )
    
    args = parser.parse_args()
    
    # Extract arguments
    input_dir = args.input_dir
    output_dir = args.output_dir
    
    # Determine sample sizes
    collision_sample_size = args.collision_size or args.sample_size or 10000
    driver_sample_size = args.driver_size or args.sample_size or 5000
    
    # Check if input directory exists
    if not os.path.exists(input_dir):
        print(f"Error: Input directory '{input_dir}' does not exist")
        sys.exit(1)
    
    # Check for raw data files
    collision_file = os.path.join(input_dir, 'Traffic_Collisions_LowerMainland.csv')
    driver_pattern = os.path.join(input_dir, '*Active DL Count*.csv')
    driver_files = glob.glob(driver_pattern)
    
    if not os.path.exists(collision_file):
        print(f"Error: Traffic collision file not found: {collision_file}")
        sys.exit(1)
    
    if not driver_files:
        print(f"Error: No driver data files found matching: {driver_pattern}")
        sys.exit(1)
    
    print(f"Generating sample datasets from {input_dir} to {output_dir}...")
    print("Creating samples of raw BC data files for processing with bc_data.py")
    print("=" * 70)
    
    success_count = 0
    total_files = 0
    
    # 1. Sample the collision data
    total_files += 1
    collision_output = os.path.join(output_dir, 'Traffic_Collisions_LowerMainland.csv')
    if sample_dataset(collision_file, collision_output, sample_size=collision_sample_size):
        success_count += 1
    print("-" * 50)
    
    # 2. Sample the driver data files
    for driver_file in sorted(driver_files):
        total_files += 1
        filename = os.path.basename(driver_file)
        driver_output = os.path.join(output_dir, filename)
        if sample_dataset(driver_file, driver_output, sample_size=driver_sample_size):
            success_count += 1
        print("-" * 50)
    
    print(f"\nCompleted: {success_count}/{total_files} sample datasets generated")
    
    # Update .gitignore to include sample data
    print("\nUpdating .gitignore to include sample data...")
    gitignore_addition = f"""
# Include sample raw data for testing (but exclude original large datasets)
!{output_dir}/Traffic_Collisions_LowerMainland.csv
!{output_dir}/*Active DL Count*.csv
"""
    
    try:
        with open('.gitignore', 'a') as f:
            f.write(gitignore_addition)
        print(f"Added sample data exception to .gitignore for {output_dir}")
    except Exception as e:
        print(f"Could not update .gitignore: {e}")
    
    print("\nSample generation complete!")
    print(f"Sample files created in: {output_dir}")
    print("These sample files are raw data that can be processed with bc_data.py")
    print(f"\nNext steps:")
    print(f"1. Process the sample data: python bc_data.py {output_dir} processed_sample")
    print(f"2. Run analysis: python bc_analysis.py processed_sample results")

if __name__ == "__main__":
    main()
