#!/usr/bin/env python3
"""
BC Traffic Data Processing Script

This script processes raw BC traffic collision and active driver license data
into the standardized format required by bc_analysis.py.

Processes:
1. Traffic_Collisions_LowerMainland.csv -> traffic_collisions_bc.csv
2. *Active DL Count*.csv files -> active_drivers_bc.csv

Usage:
    python bc_data.py [input_directory] [output_directory]
    
Example:
    python bc_data.py . .
    python bc_data.py /path/to/raw/data /path/to/processed/data
"""

import pandas as pd
import numpy as np
import glob
import sys
import os
import argparse
from pathlib import Path

# Traffic collision processing configuration
COLLISION_FILE = 'Traffic_Collisions_LowerMainland.csv'
COLLISION_HEADER_MAP = {
    'Date Of Loss Year': 'year',
    'Municipality Name': 'region',
}

# Driver data processing configuration
DRIVER_FILE_PATTERN = '*Active DL Count*.csv'

# Target municipalities - Lower Mainland cities
TARGET_MUNICIPALITIES = [
    'BURNABY', 'SURREY', 'VANCOUVER', 'RICHMOND', 'LANGLEY', 'ABBOTSFORD',
    'NORTH VANCOUVER', 'COQUITLAM', 'DELTA', 'CHILLIWACK', 'MAPLE RIDGE',
    'NEW WESTMINSTER', 'WEST VANCOUVER', 'PORT COQUITLAM', 'MISSION',
    'PORT MOODY', 'SQUAMISH', 'PITT MEADOWS', 'WHISTLER', 'HOPE'
]

# Region name mapping for data consistency (uppercase keys -> title case values)
REGION_MAPPING = {
    'VANCOUVER': 'Vancouver',
    'SURREY': 'Surrey', 
    'BURNABY': 'Burnaby',
    'RICHMOND': 'Richmond',
    'LANGLEY': 'Langley',
    'NORTH VANCOUVER': 'North Vancouver',
    'WEST VANCOUVER': 'West Vancouver',
    'NEW WESTMINSTER': 'New Westminster',
    'PORT COQUITLAM': 'Port Coquitlam',
    'PORT MOODY': 'Port Moody',
    'COQUITLAM': 'Coquitlam',
    'DELTA': 'Delta',
    'MISSION': 'Mission',
    'PITT MEADOWS': 'Pitt Meadows',
    'WHITE ROCK': 'White Rock',
    'BOWEN ISLAND': 'Bowen Island',
    'ANMORE': 'Anmore',
    'BELCARRA': 'Belcarra',
    'LIONS BAY': 'Lions Bay',
    'MAPLE RIDGE': 'Maple Ridge',
    'CHILLIWACK': 'Chilliwack',
    'ABBOTSFORD': 'Abbotsford',
    'WHISTLER': 'Whistler',
    'SQUAMISH': 'Squamish',
    'PEMBERTON': 'Pemberton',
    'AGASSIZ': 'Agassiz',
    'HOPE': 'Hope',
    'HARRISON HOT SPRINGS': 'Harrison Hot Springs',
    'GIBSONS': 'Gibsons',
    'SECHELT': 'Sechelt'
}

# Lower Mainland municipalities derived from region mapping values
LOWER_MAINLAND_MUNICIPALITIES = set(REGION_MAPPING.values())

def process_traffic_collisions(input_dir, output_dir):
    """
    Process traffic collision data into standardized format.
    
    Args:
        input_dir: Directory containing Traffic_Collisions_LowerMainland.csv
        output_dir: Directory where traffic_collisions_bc.csv will be saved
    
    Returns:
        bool: Success status
    """
    collision_file = os.path.join(input_dir, COLLISION_FILE)
    
    if not os.path.exists(collision_file):
        print(f"Warning: {collision_file} not found, skipping collision processing")
        return False
    
    try:
        # Read the CSV file
        df = pd.read_csv(collision_file)
        
        # Get used columns and translate to standardized names
        df = df[list(COLLISION_HEADER_MAP.keys())]
        df = df.rename(columns=COLLISION_HEADER_MAP)
        
        # Filter for target municipalities
        df = df[df['region'].isin(TARGET_MUNICIPALITIES)]
        
        # Group by municipality and year, aggregate counts
        df_counts = df.groupby(['year', 'region']).size().reset_index(name='count')
        
        # Save processed data
        output_file = os.path.join(output_dir, 'traffic_collisions_bc.csv')
        df_counts.to_csv(output_file, index=False)
        
        print(f"Traffic collisions: {len(df_counts)} records, {df_counts['region'].nunique()} municipalities, {df_counts['count'].sum():,} total collisions")
        
        return True
        
    except Exception as e:
        print(f"Error processing collision data: {e}")
        return False

def process_active_driver_data(input_dir, output_dir):
    """
    Process active driver license data into standardized format.
    
    Args:
        input_dir: Directory containing *Active DL Count*.csv files
        output_dir: Directory where active_drivers_bc.csv will be saved
    
    Returns:
        bool: Success status
    """
    driver_pattern = os.path.join(input_dir, DRIVER_FILE_PATTERN)
    driver_files = glob.glob(driver_pattern)
    
    if not driver_files:
        print(f"Warning: No driver data files found matching {driver_pattern}")
        return False
    
    try:
        all_driver_data = []
        
        for file_path in sorted(driver_files):
            # Extract year from filename
            filename = Path(file_path).name
            year = int(filename.split(' ')[0])
            
            # Read the CSV file
            df = pd.read_csv(file_path)
            
            # Filter for Lower Mainland only
            df_lower_mainland = df[df['Region'] == 'Lower Mainland'].copy()
            
            if len(df_lower_mainland) == 0:
                continue
            
            # Sum driver counts by municipality (Dlno field contains the actual counts)
            municipality_counts = df_lower_mainland.groupby('Municipality')['Dlno'].sum().reset_index()
            municipality_counts['year'] = year
            municipality_counts.columns = ['municipality', 'active_drivers', 'year']
            
            # Normalize municipality names to title case for consistent matching
            municipality_counts['municipality'] = municipality_counts['municipality'].str.title()
            
            # Filter for Lower Mainland municipalities
            municipality_counts = municipality_counts[
                municipality_counts['municipality'].isin(LOWER_MAINLAND_MUNICIPALITIES)
            ]
            
            all_driver_data.append(municipality_counts)
        
        if all_driver_data:
            # Combine all years
            combined_df = pd.concat(all_driver_data, ignore_index=True)
            final_df = combined_df[['year', 'municipality', 'active_drivers']]
            
            # Save processed data
            output_file = os.path.join(output_dir, 'active_drivers_bc.csv')
            final_df.to_csv(output_file, index=False)
            
            print(f"Active drivers: {len(final_df)} records, {len(final_df['municipality'].unique())} municipalities, {len(final_df['year'].unique())} years")
            
            return True
        else:
            print("No driver data could be processed")
            return False
            
    except Exception as e:
        print(f"Error processing driver data: {e}")
        return False

def main():
    """Process BC traffic collision and driver data."""
    
    # Set up argument parser
    parser = argparse.ArgumentParser(
        description="Process BC traffic collision and active driver license data into standardized format.",
        epilog="""
Examples:
  %(prog)s                           # Use current directory for input and output
  %(prog)s . .                       # Same as above, explicit
  %(prog)s data/ processed/          # Specify different directories
  
Expected input files:
  - Traffic_Collisions_LowerMainland.csv
  - *Active DL Count*.csv (multiple years)

Generated output files:
  - traffic_collisions_bc.csv
  - active_drivers_bc.csv
        """,
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        'input_dir',
        nargs='?',
        default='.',
        help='Directory containing raw BC data files (default: current directory)'
    )
    
    parser.add_argument(
        'output_dir', 
        nargs='?',
        default='.',
        help='Directory where processed files will be saved (default: current directory)'
    )
    
    args = parser.parse_args()
    input_dir = args.input_dir
    output_dir = args.output_dir
    
    # Check if input directory exists
    if not os.path.exists(input_dir):
        print(f"Error: Input directory '{input_dir}' does not exist")
        sys.exit(1)
    
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    print("BC Traffic Data Processing")
    print("=" * 30)
    
    # Process both types of data
    collision_success = process_traffic_collisions(input_dir, output_dir)
    driver_success = process_active_driver_data(input_dir, output_dir)
    
    print("=" * 30)
    if collision_success and driver_success:
        print("All processing completed successfully!")
    else:
        print("Some processing failed. Check messages above.")
        return 1
    
    return 0

if __name__ == '__main__':
    exit(main())
