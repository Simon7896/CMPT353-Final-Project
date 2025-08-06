# BC Traffic Collision Analysis

## Table of contents
- [Overview](#overview)
- [Quick Start](#quick-start)
- [Scripts](#scripts)
- [Data](#data)
- [Output](#output)
- [Testing](#testing)

## Overview

Analyzes traffic collision rates vs. driver populations in BC's Lower Mainland using statistical correlation, time series analysis, and municipality comparisons (2020-2024).

**Data Sources:**
- [ICBC Reported Crashes](https://public.tableau.com/app/profile/icbc/viz/ICBCReportedCrashes/ICBCReportedCrashes)
- [ICBC Driver License Data](https://public.tableau.com/app/profile/icbc/viz/PublicDatasetDashboard-Activedriverlicencesroadtestsandknowledgetests/DriverLicensing)

## Quick Start

```bash
pip install -r requirements.txt
./run.sh
```

## Scripts

- **`run.sh`** - Complete pipeline (uses sample data)
- **`generate_sample_data.py`** - Creates subset of original dataset for GitHub upload
- **`bc_data.py`** - Processes dataset  
- **`bc_analysis.py`** - Statistical analysis and plots

```bash
# Manual workflow
python generate_sample_data.py data/BC samples 1000
python bc_data.py samples processed  
python bc_analysis.py processed results
```

## Data

**Sample Data (784KB):** Ready-to-use data in `data/sample_for_repo/`
- 1,000 collision records (2020-2024)
- 1,000 driver records per year

## Output

- `bc_collision_analysis.png` - Time series and municipality plots
- `bc_correlation_analysis.png` - Statistical correlation analysis  
- `bc_collision_driver_analysis.csv` - Complete dataset
- Console statistics and test results

## Testing

```bash
./run.sh              # Complete pipeline  
```

Results in `output/` directory.