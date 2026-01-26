#!/usr/bin/env python3
"""Quick statistics for any health metric."""

import sys
import pandas as pd
from pathlib import Path


def main():
    """Display quick statistics for a metric."""

    if len(sys.argv) < 2:
        print("Usage: python quick_stats.py <metric_name>")
        print("\nExamples:")
        print("  python quick_stats.py step_count")
        print("  python quick_stats.py heart_rate")
        print("  python quick_stats.py sleep_analysis")
        print("\nAvailable metrics in: converted_data/raw/csv/records/")
        return

    metric = sys.argv[1]
    file_path = Path(f'converted_data/raw/csv/records/{metric}.csv')

    if not file_path.exists():
        print(f"Error: Metric '{metric}' not found.")
        print(f"Looking for: {file_path}")
        print("\nTip: Check available metrics with: ls converted_data/raw/csv/records/")
        return

    print(f"=== {metric.replace('_', ' ').title()} ===\n")
    print("Loading data...")

    # Load data
    df = pd.read_csv(file_path)

    print(f"Total records: {len(df):,}")
    print(f"\nColumns: {', '.join(df.columns)}")

    # Date range
    if 'start_date' in df.columns:
        df['start_date'] = pd.to_datetime(df['start_date'])
        print(f"Date range: {df['start_date'].min().date()} to {df['start_date'].max().date()}")

    # Value statistics
    if 'value' in df.columns:
        df['value'] = pd.to_numeric(df['value'], errors='coerce')
        print(f"\n=== Value Statistics ===")
        print(f"Mean: {df['value'].mean():.2f}")
        print(f"Median: {df['value'].median():.2f}")
        print(f"Min: {df['value'].min():.2f}")
        print(f"Max: {df['value'].max():.2f}")
        print(f"Std dev: {df['value'].std():.2f}")

        # Unit
        if 'unit' in df.columns:
            units = df['unit'].unique()
            if len(units) == 1:
                print(f"Unit: {units[0]}")

    # Source breakdown
    if 'source_name' in df.columns:
        print(f"\n=== By Source ===")
        source_counts = df['source_name'].value_counts()
        for source, count in source_counts.items():
            print(f"{source}: {count:,} records")

    # Sample data
    print(f"\n=== Sample Data (first 3 rows) ===")
    print(df.head(3).to_string())

    print("\n✓ Done!")


if __name__ == '__main__':
    main()
