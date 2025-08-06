import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
import glob
import sys
from scipy.stats import pearsonr, mannwhitneyu
import seaborn as sns
from dataclasses import dataclass

# Set seaborn style for all plots
sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams['figure.facecolor'] = 'white'

@dataclass
class AnalysisConfig:
    """Configuration class for BC collision analysis."""
    data_dir: str = 'data/BC'
    output_dir: str = '.'
    plot_dpi: int = 300
    header_width: int = 70
    subheader_width: int = 50
    
    # Plotting configuration
    default_figsize_large: tuple = (16, 12)
    default_figsize_medium: tuple = (14, 12)
    scatter_alpha: float = 0.6
    scatter_size: int = 50
    bar_alpha: float = 0.7
    line_width: int = 2
    marker_size: int = 6
    grid_alpha: float = 0.3
    
    @property
    def collision_file(self) -> str:
        return f'{self.data_dir}/traffic_collisions_bc.csv'
    
    @property
    def driver_file(self) -> str:
        return f'{self.data_dir}/active_drivers_bc.csv'
    
    @property
    def driver_file_pattern(self) -> str:
        """Legacy pattern for raw driver files (fallback compatibility)."""
        return f'{self.data_dir}/*Active DL Count*.csv'

# Configuration instance
CONFIG = AnalysisConfig()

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

# Lower Mainland municipalities automatically derived from region mapping values
LOWER_MAINLAND_MUNICIPALITIES = set(REGION_MAPPING.values())

def print_section_header(title, width=CONFIG.header_width):
    """Print a formatted section header."""
    print("\n" + "=" * width)
    print(title)
    print("=" * width)

def print_subsection_header(title, width=CONFIG.subheader_width):
    """Print a formatted subsection header."""
    print(f"\n{title}")
    print("-" * width)

def interpret_correlation(corr):
    """Interpret correlation strength based on coefficient value."""
    abs_corr = abs(corr)
    if abs_corr >= 0.8:
        return "Very Strong"
    elif abs_corr >= 0.6:
        return "Strong"
    elif abs_corr >= 0.4:
        return "Moderate"
    elif abs_corr >= 0.2:
        return "Weak"
    else:
        return "Very Weak"

def save_plot(filename, dpi=CONFIG.plot_dpi):
    """Save plot with consistent formatting."""
    plt.tight_layout()
    plt.savefig(f"{CONFIG.output_dir}/{filename}", dpi=dpi, bbox_inches='tight')
    print(f"Plot saved as '{filename}'")

def create_color_mapping(categories):
    """
    Create a consistent color mapping for categories.
    
    Args:
        categories: List of category names
    
    Returns:
        dict: Mapping of category names to colors
    """
    colors = plt.colormaps.get_cmap('tab20')(np.linspace(0, 1, len(categories)))
    return dict(zip(categories, colors))

def setup_axis_style(ax, title, xlabel, ylabel, grid=True, title_fontsize=14):
    """
    Apply consistent styling to a plot axis.
    
    Args:
        ax: Matplotlib axis object
        title: Plot title
        xlabel: X-axis label
        ylabel: Y-axis label
        grid: Whether to show grid
        title_fontsize: Font size for title
    """
    ax.set_title(title, fontsize=title_fontsize, fontweight='bold')
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    if grid:
        ax.grid(True, alpha=CONFIG.grid_alpha)

def plot_municipality_time_series(ax, data, y_column, color_map, marker='o', show_labels=False):
    """
    Plot time series data for each municipality.
    
    Args:
        ax: Matplotlib axis object
        data: DataFrame with municipality data
        y_column: Column name for y-axis data
        color_map: Dictionary mapping municipality names to colors
        marker: Marker style for data points
        show_labels: Whether to include municipality labels for legend
    """
    municipalities = sorted(data['municipality'].unique())
    
    for municipality in municipalities:
        muni_data = data[data['municipality'] == municipality].sort_values('year')
        label = municipality if show_labels else None
        ax.plot(muni_data['year'], muni_data[y_column], 
                marker=marker, linewidth=CONFIG.line_width, markersize=CONFIG.marker_size, 
                color=color_map[municipality], label=label)

def create_significance_bar_chart(ax, x_data, y_data, significance_data, title, xlabel, ylabel):
    """
    Create a bar chart with color-coded significance.
    
    Args:
        ax: Matplotlib axis object
        x_data: X-axis data
        y_data: Y-axis data (bar heights)
        significance_data: Boolean array indicating significance
        title: Plot title
        xlabel: X-axis label
        ylabel: Y-axis label
    """
    colors = ['red' if sig else 'blue' for sig in significance_data]
    ax.bar(x_data, y_data, color=colors, alpha=CONFIG.bar_alpha)
    ax.axhline(y=0, color='black', linestyle='-', alpha=CONFIG.grid_alpha)
    setup_axis_style(ax, title, xlabel, ylabel)

def create_horizontal_significance_bar_chart(ax, categories, values, significance_data, title, xlabel, ylabel=""):
    """
    Create a horizontal bar chart with color-coded significance.
    
    Args:
        ax: Matplotlib axis object
        categories: Category names (for y-axis)
        values: Values for bar lengths
        significance_data: Boolean array indicating significance
        title: Plot title
        xlabel: X-axis label
        ylabel: Y-axis label (optional)
    """
    colors = ['red' if sig else 'blue' for sig in significance_data]
    y_positions = range(len(categories))
    
    ax.barh(y_positions, values, color=colors, alpha=CONFIG.bar_alpha)
    ax.set_yticks(y_positions)
    ax.set_yticklabels(categories, fontsize=8)
    ax.axvline(x=0, color='black', linestyle='-', alpha=CONFIG.grid_alpha)
    setup_axis_style(ax, title, xlabel, ylabel)

def create_scatter_with_trendline(ax, x_data, y_data, title, xlabel, ylabel, 
                                 color='auto', alpha=CONFIG.scatter_alpha, s=CONFIG.scatter_size):
    """
    Create a scatter plot with optional trend line.
    
    Args:
        ax: Matplotlib axis object
        x_data: X-axis data
        y_data: Y-axis data
        title: Plot title
        xlabel: X-axis label
        ylabel: Y-axis label
        color: Point color (or 'auto' for default)
        alpha: Point transparency
        s: Point size
    
    Returns:
        tuple: (correlation coefficient, p-value) from trend line
    """
    scatter_color = None if color == 'auto' else color
    ax.scatter(x_data, y_data, alpha=alpha, s=s, c=scatter_color)
    
    # Add trend line
    z = np.polyfit(x_data, y_data, 1)
    p = np.poly1d(z)
    ax.plot(x_data, p(x_data), "r--", alpha=0.8)
    
    setup_axis_style(ax, title, xlabel, ylabel)

def calculate_correlation(x_data, y_data, label=""):
    """
    Calculate Pearson correlation for given data.
    
    Args:
        x_data: Independent variable data
        y_data: Dependent variable data
        label: Optional label for the correlation (for error reporting)
    
    Returns:
        dict: Dictionary containing correlation coefficient, p-value, and significance
    """
    try:
        correlation, p_value = pearsonr(x_data, y_data)
        
        return {
            'correlation': float(correlation),
            'p_value': float(p_value),
            'significant': float(p_value) < 0.05,
            'n_observations': len(x_data)
        }
    except Exception as e:
        print(f"Error calculating correlation for {label}: {e}")
        return {
            'correlation': 0.0,
            'p_value': 1.0,
            'significant': False,
            'n_observations': 0
        }

def summarize_correlations(yearly_correlations, municipal_correlations):
    """
    Generate summary statistics for correlation analysis.
    
    Args:
        yearly_correlations: List of yearly correlation results
        municipal_correlations: List of municipal correlation results
    
    Returns:
        dict: Summary statistics
    """
    significant_years = sum(1 for y in yearly_correlations if y['significant'])
    significant_municipalities = sum(1 for m in municipal_correlations if m['significant'])
    
    avg_yearly_corr = np.mean([y['correlation'] for y in yearly_correlations]) if yearly_correlations else 0.0
    avg_municipal_corr = np.mean([m['correlation'] for m in municipal_correlations]) if municipal_correlations else 0.0
    
    return {
        'significant_years': significant_years,
        'total_years': len(yearly_correlations),
        'significant_municipalities': significant_municipalities,
        'total_municipalities': len(municipal_correlations),
        'avg_yearly_corr': avg_yearly_corr,
        'avg_municipal_corr': avg_municipal_corr
    }

def load_active_driver_counts():
    """
    Load preprocessed active driver counts for each year and municipality in BC.
    Falls back to processing raw files if preprocessed data is not available.
    
    Returns:
        DataFrame with columns ['year', 'municipality', 'active_drivers']
    """
    driver_file = f'{CONFIG.data_dir}/active_drivers_bc.csv'
    
    # Try loading preprocessed data first
    if Path(driver_file).exists():
        try:
            df = pd.read_csv(driver_file)
            # Ensure we have the expected columns
            expected_columns = ['year', 'municipality', 'active_drivers']
            if all(col in df.columns for col in expected_columns):
                return df[expected_columns]
            else:
                print(f"Warning: Preprocessed file {driver_file} has incorrect columns, falling back to raw data")
        except Exception as e:
            print(f"Warning: Error reading preprocessed file {driver_file}: {e}, falling back to raw data")
    
    # Fallback to processing raw files
    print("Loading driver data from raw files (consider running bc_data.py for better performance)")
    return load_active_driver_counts_from_raw()

def load_active_driver_counts_from_raw():
    """
    Load active driver counts from raw files (fallback for backwards compatibility).
    
    Returns:
        DataFrame with columns ['year', 'municipality', 'active_drivers']
    """
    # Find all active driver count files
    driver_files = glob.glob(CONFIG.driver_file_pattern)
    
    all_driver_data = []
    
    for file_path in driver_files:
        # Extract year from filename
        filename = Path(file_path).name
        year = int(filename.split(' ')[0])
        
        try:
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
            
        except Exception as e:
            print(f"Error processing {file_path}: {e}")
    
    if all_driver_data:
        combined_df = pd.concat(all_driver_data, ignore_index=True)
        return combined_df[['year', 'municipality', 'active_drivers']]
    else:
        raise ValueError("No driver data files could be loaded")

def load_bc_traffic_collisions():
    """
    Load BC traffic collision data.
    
    Returns:
        DataFrame with traffic collision data
    """
    if Path(CONFIG.collision_file).exists():
        df = pd.read_csv(CONFIG.collision_file)
        df['municipality'] = df['region'].map(REGION_MAPPING)
        # Filter out unmapped regions
        df = df[df['municipality'].notna()]
        
        return df[['year', 'municipality', 'count']]
    else:
        raise FileNotFoundError(f"Traffic collision file not found: {CONFIG.collision_file}")

def merge_collision_and_driver_data(collision_data, driver_data):
    """
    Merge collision and driver data and calculate normalized rates.
    
    Args:
        collision_data: DataFrame with collision counts
        driver_data: DataFrame with active driver counts
    
    Returns:
        DataFrame with merged data and calculated rates
    """
    # Merge the datasets
    merged_data = pd.merge(
        collision_data,
        driver_data,
        on=['year', 'municipality'],
        how='inner'
    )
    
    # Calculate collisions per 1000 drivers
    merged_data['collisions_per_1000_drivers'] = (merged_data['count'] / merged_data['active_drivers']) * 1000
    
    return merged_data

def create_bc_collision_rate_plot(data):
    """
    Create plots showing collision rates per 1000 drivers for BC municipalities.
    
    Args:
        data: DataFrame with merged collision and driver data
    """
    # Create subplots for absolute counts and normalized rates
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=CONFIG.default_figsize_medium)
    
    # Get municipalities and create consistent color mapping
    municipalities = sorted(data['municipality'].unique())
    color_map = create_color_mapping(municipalities)
    
    # Plot 1: Absolute collision counts (no legend)
    plot_municipality_time_series(ax1, data, 'count', color_map, marker='o', show_labels=False)
    setup_axis_style(ax1, 'Traffic Collisions in Lower Mainland Municipalities (Absolute Counts)', 
                     'Year', 'Number of Collisions')
    
    # Plot 2: Normalized collision rates per 1000 drivers (with shared legend)
    plot_municipality_time_series(ax2, data, 'collisions_per_1000_drivers', color_map, 
                                 marker='s', show_labels=True)
    setup_axis_style(ax2, 'Traffic Collision Rates per 1000 Active Drivers', 
                     'Year', 'Collisions per 1000 Active Drivers')
    
    # Create a single legend for both plots, positioned outside the plot area
    ax2.legend(bbox_to_anchor=(1.05, 1), loc='upper left', 
               title='Municipalities', title_fontsize=12)
    
    save_plot('bc_collision_analysis.png')


def statistical_correlation_analysis(data):
    """
    Perform statistical correlation analysis between active driver counts and collisions.
    
    Args:
        data: DataFrame with merged collision and driver data
    """
    print_section_header("STATISTICAL CORRELATION ANALYSIS")
    
    # Overall correlation across all municipalities and years
    print_subsection_header("1. OVERALL CORRELATION (All municipalities, all years)")
    
    overall_corr = calculate_correlation(data['active_drivers'], data['count'], "overall")
    
    print(f"Pearson correlation coefficient: {overall_corr['correlation']:.4f}")
    print(f"P-value: {overall_corr['p_value']:.6f}")
    print(f"Correlation strength: {interpret_correlation(overall_corr['correlation'])}")
    
    # Year-by-year correlation analysis
    print_subsection_header("2. YEAR-BY-YEAR CORRELATION ANALYSIS")
    
    yearly_correlations = []
    for year in sorted(data['year'].unique()):
        year_data = data[data['year'] == year]
        if len(year_data) > 2:  # Need at least 3 points for correlation
            year_corr = calculate_correlation(
                year_data['active_drivers'], 
                year_data['count'], 
                f"year {year}"
            )
            
            yearly_correlations.append({
                'year': year,
                'correlation': year_corr['correlation'],
                'p_value': year_corr['p_value'],
                'significant': year_corr['significant'],
                'n_municipalities': len(year_data)
            })
            
            print(f"{year}: r = {year_corr['correlation']:.4f}, p = {year_corr['p_value']:.4f}, "
                  f"n = {len(year_data)} municipalities")
    
    # Municipality-specific correlation (across years)
    print_subsection_header("3. MUNICIPALITY-SPECIFIC CORRELATION (Across years)")
    
    municipal_correlations = []
    for municipality in sorted(data['municipality'].unique()):
        muni_data = data[data['municipality'] == municipality]
        if len(muni_data) > 2:  # Need at least 3 years for correlation
            muni_corr = calculate_correlation(
                muni_data['active_drivers'], 
                muni_data['count'], 
                f"municipality {municipality}"
            )
            
            municipal_correlations.append({
                'municipality': municipality,
                'correlation': muni_corr['correlation'],
                'p_value': muni_corr['p_value'],
                'significant': muni_corr['significant'],
                'n_years': len(muni_data)
            })
    
    # Sort by correlation strength
    municipal_correlations.sort(key=lambda x: abs(x['correlation']), reverse=True)
    
    print("Top 5 municipalities by correlation strength:")
    for i, result in enumerate(municipal_correlations[:5], 1):
        print(f"{i:2d}. {result['municipality']:<20} r = {result['correlation']:+.4f}, "
              f"p = {result['p_value']:.4f}")
    
    # Statistical summary
    print_subsection_header("4. STATISTICAL SUMMARY")
    
    summary = summarize_correlations(yearly_correlations, municipal_correlations)
    
    print(f"Years with significant correlation: {summary['significant_years']}/{summary['total_years']}")
    print(f"Municipalities with significant correlation: {summary['significant_municipalities']}/{summary['total_municipalities']}")
    
    print(f"\nAverage yearly correlation: {summary['avg_yearly_corr']:.4f}")
    print(f"Average municipal correlation: {summary['avg_municipal_corr']:.4f}")
    
    # Create correlation visualization
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=CONFIG.default_figsize_large)
    
    # Overall scatter plot with trend line
    create_scatter_with_trendline(
        ax1, data['active_drivers'], data['count'], 
        f'Overall Correlation\nr = {overall_corr["correlation"]:.4f}, p = {overall_corr["p_value"]:.4f}',
        'Active Drivers', 'Number of Collisions'
    )
    
    # Year-by-year correlations
    years = [y['year'] for y in yearly_correlations]
    year_corrs = [y['correlation'] for y in yearly_correlations]
    year_significance = [y['significant'] for y in yearly_correlations]
    
    create_significance_bar_chart(
        ax2, years, year_corrs, year_significance,
        'Yearly Correlations\n(Red = significant, Blue = not significant)',
        'Year', 'Correlation Coefficient'
    )
    
    # Municipality correlations (top 15)
    top_munis = municipal_correlations[:15]
    muni_names = [m['municipality'] for m in top_munis]
    muni_corrs = [m['correlation'] for m in top_munis]
    muni_significance = [m['significant'] for m in top_munis]
    
    create_horizontal_significance_bar_chart(
        ax3, muni_names, muni_corrs, muni_significance,
        'Municipal Correlations (Top 15)\n(Red = significant, Blue = not significant)',
        'Correlation Coefficient'
    )
    
    # Collision rate vs driver count scatter
    ax4.scatter(data['active_drivers'], data['collisions_per_1000_drivers'], 
               alpha=CONFIG.scatter_alpha, s=CONFIG.scatter_size, c='green')
    setup_axis_style(ax4, 'Driver Count vs Collision Rate\n(Rate normalization effect)',
                     'Active Drivers', 'Collisions per 1000 Drivers')
    
    save_plot('bc_correlation_analysis.png')
    
    # Statistical summary
    print_subsection_header("5. STATISTICAL SUMMARY")
    
    print(f"Overall correlation strength: {interpret_correlation(overall_corr['correlation'])} (r = {overall_corr['correlation']:.4f})")
    print(f"Years with significant correlation: {summary['significant_years']}/{summary['total_years']}")
    print(f"Municipalities with significant correlation: {summary['significant_municipalities']}/{summary['total_municipalities']}")
    print(f"Average yearly correlation: {summary['avg_yearly_corr']:.4f}")
    print(f"Average municipal correlation: {summary['avg_municipal_corr']:.4f}")

def mann_whitney_analysis(data):
    """
    Perform Mann-Whitney U tests to compare collision rates between different groups.
    
    Args:
        data: DataFrame with merged collision and driver data
    """
    print("\n" + "="*70)
    print("MANN-WHITNEY U TEST ANALYSIS")
    print("="*70)
    
    # Test 1: High vs Low driver population municipalities
    print("\n1. HIGH vs LOW DRIVER POPULATION MUNICIPALITIES")
    print("-" * 50)
    
    # Calculate median driver count to split municipalities
    median_drivers = data.groupby('municipality')['active_drivers'].mean().median()
    municipality_driver_avg = data.groupby('municipality')['active_drivers'].mean()
    
    high_driver_munis = municipality_driver_avg[municipality_driver_avg >= median_drivers].index
    low_driver_munis = municipality_driver_avg[municipality_driver_avg < median_drivers].index
    
    high_driver_rates = data[data['municipality'].isin(high_driver_munis)]['collisions_per_1000_drivers']
    low_driver_rates = data[data['municipality'].isin(low_driver_munis)]['collisions_per_1000_drivers']
    
    mw_result1 = mannwhitneyu(high_driver_rates, low_driver_rates, alternative='two-sided')
    mw_statistic1 = mw_result1.statistic if hasattr(mw_result1, 'statistic') else mw_result1[0]
    mw_pvalue1 = mw_result1.pvalue if hasattr(mw_result1, 'pvalue') else mw_result1[1]
    
    print(f"High driver population municipalities (n={len(high_driver_munis)})")
    print(f"Low driver population municipalities (n={len(low_driver_munis)})")
    print(f"\nMedian collision rates:")
    print(f"  High driver municipalities: {high_driver_rates.median():.2f} per 1000 drivers")
    print(f"  Low driver municipalities: {low_driver_rates.median():.2f} per 1000 drivers")
    print(f"\nMann-Whitney U statistic: {mw_statistic1:.2f}")
    print(f"P-value: {mw_pvalue1:.6f}")
    
    # Test 3: Urban vs Suburban/Rural municipalities
    print("\n2. URBAN vs SUBURBAN/RURAL MUNICIPALITIES")
    print("-" * 50)
    
    # Define urban municipalities (largest ones)
    urban_munis = ['Vancouver', 'Surrey', 'Burnaby', 'Richmond', 'Langley', 'North Vancouver']
    suburban_rural_munis = [m for m in data['municipality'].unique() if m not in urban_munis]
    
    urban_rates = data[data['municipality'].isin(urban_munis)]['collisions_per_1000_drivers']
    suburban_rural_rates = data[data['municipality'].isin(suburban_rural_munis)]['collisions_per_1000_drivers']
    
    mw_result3 = mannwhitneyu(urban_rates, suburban_rural_rates, alternative='two-sided')
    mw_statistic3 = mw_result3.statistic if hasattr(mw_result3, 'statistic') else mw_result3[0]
    mw_pvalue3 = mw_result3.pvalue if hasattr(mw_result3, 'pvalue') else mw_result3[1]
    
    print(f"Urban municipalities (n={len(urban_munis)})")
    print(f"Suburban/Rural municipalities (n={len(suburban_rural_munis)})")
    
    print(f"\nMedian collision rates:")
    print(f"  Urban municipalities: {urban_rates.median():.2f} per 1000 drivers")
    print(f"  Suburban/Rural municipalities: {suburban_rural_rates.median():.2f} per 1000 drivers")
    
    print(f"\nMann-Whitney U statistic: {mw_statistic3:.2f}")
    print(f"P-value: {mw_pvalue3:.6f}")
    
    # Test 4: Year-by-year comparisons
    print("\n3. YEAR-BY-YEAR COMPARISONS")
    print("-" * 50)
    
    years = sorted(data['year'].unique())
    print("Pairwise Mann-Whitney U tests between years:")
    
    for i in range(len(years)):
        for j in range(i+1, len(years)):
            year1, year2 = years[i], years[j]
            rates1 = data[data['year'] == year1]['collisions_per_1000_drivers']
            rates2 = data[data['year'] == year2]['collisions_per_1000_drivers']
            
            mw_result = mannwhitneyu(rates1, rates2, alternative='two-sided')
            mw_stat = mw_result.statistic if hasattr(mw_result, 'statistic') else mw_result[0]
            mw_p = mw_result.pvalue if hasattr(mw_result, 'pvalue') else mw_result[1]
            
            significance = "***" if mw_p < 0.001 else "**" if mw_p < 0.01 else "*" if mw_p < 0.05 else "ns"
            
            print(f"  {year1} vs {year2}: U = {mw_stat:.2f}, p = {mw_p:.4f} {significance}")
    
    # Statistical summary
    print("\n4. MANN-WHITNEY U TEST SUMMARY")
    print("-" * 50)
    
    tests_results = [
        ("High vs Low Driver Population", mw_pvalue1),
        ("Urban vs Suburban/Rural", mw_pvalue3)
    ]
    
    significant_tests = sum(1 for _, p in tests_results if p < 0.05)
    
    print(f"Significant group differences found: {significant_tests}/{len(tests_results)}")
    
    for test_name, p_value in tests_results:
        significance_level = "***" if p_value < 0.001 else "**" if p_value < 0.01 else "*" if p_value < 0.05 else "ns"
        print(f"  {test_name}: p = {p_value:.4f} {significance_level}")
    

def create_summary_statistics_bc(data):
    """
    Create summary statistics for BC analysis.
    
    Args:
        data: DataFrame with merged collision and driver data
    """
    print_section_header("BC LOWER MAINLAND TRAFFIC COLLISION ANALYSIS")
    
    # Summary by municipality
    municipality_stats = data.groupby('municipality').agg({
        'count': ['sum', 'mean'],
        'active_drivers': 'mean',
        'collisions_per_1000_drivers': 'mean'
    }).round(2)
    
    municipality_stats.columns = ['Total Collisions', 'Avg Annual Collisions', 'Avg Active Drivers', 'Avg Rate per 1000 Drivers']
    municipality_stats = municipality_stats.sort_values('Avg Rate per 1000 Drivers', ascending=False)
    
    print("\nBy Municipality (sorted by collision rate per 1000 drivers):")
    print(municipality_stats)
    
    # Year-over-year analysis
    print_section_header("YEAR-OVER-YEAR ANALYSIS")
    
    yearly_stats = data.groupby('year').agg({
        'count': 'sum',
        'active_drivers': 'sum',
        'collisions_per_1000_drivers': 'mean'
    }).round(2)
    
    yearly_stats.columns = ['Total Collisions', 'Total Active Drivers', 'Avg Rate per 1000 Drivers']
    
    print("\nYearly totals:")
    print(yearly_stats)
    
def main():
    """
    Main function to run the BC-specific traffic collision analysis.
    """
    # Parse command-line arguments
    if len(sys.argv) == 3:
        data_dir = sys.argv[1]
        output_dir = sys.argv[2]
        
        # Update configuration with command-line arguments
        global CONFIG
        CONFIG = AnalysisConfig(data_dir=data_dir, output_dir=output_dir)
        
        print(f"Using data directory: {data_dir}")
        print(f"Using output directory: {output_dir}")
        
    elif len(sys.argv) == 1:
        # Use default configuration
        print(f"Using default data directory: {CONFIG.data_dir}")
        print(f"Using default output directory: {CONFIG.output_dir}")
        
    else:
        print("Usage: python bc_analysis.py [data_directory] [output_directory]")
        print("  data_directory: Directory containing BC traffic collision and driver data")
        print("  output_directory: Directory where plots and results will be saved")
        print("  If no arguments provided, defaults to 'data/BC' and '.'")
        return 1
    
    print("BC Lower Mainland Traffic Collision Analysis")
    print("="*50)
    
    try:
        # Load data
        print("Loading data...")
        driver_data = load_active_driver_counts()
        collision_data = load_bc_traffic_collisions()
        
        # Merge the datasets
        merged_data = merge_collision_and_driver_data(collision_data, driver_data)
        
        print(f"Data loaded: {merged_data['year'].min():.0f}-{merged_data['year'].max():.0f}, "
              f"{len(merged_data['municipality'].unique())} municipalities, "
              f"{merged_data['count'].sum():,} collisions")
        
        # Generate analysis
        print("\nGenerating analysis...")
        create_bc_collision_rate_plot(merged_data)
        create_summary_statistics_bc(merged_data)
        statistical_correlation_analysis(merged_data)
        mann_whitney_analysis(merged_data)
        
        print(f"\nAnalysis complete! Check plots: bc_collision_analysis.png, bc_correlation_analysis.png")
        
        # Save the merged data with proper output directory
        output_csv = f"{CONFIG.output_dir}/bc_collision_driver_analysis.csv"
        merged_data.to_csv(output_csv, index=False)
        print(f"Data saved: {output_csv}")
        
    except Exception as e:
        print(f"Error: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
