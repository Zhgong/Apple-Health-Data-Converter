#!/usr/bin/env python3
"""Analyze heart rate data from converted Apple Health export."""

import pandas as pd
from pathlib import Path
from datetime import datetime


def main():
    """Analyze heart rate data."""

    hr_file = Path('converted_data/raw/csv/records/heart_rate.csv')

    if not hr_file.exists():
        print("Error: Heart rate data not found.")
        print("Please run the converter first.")
        return

    print("=== Heart Rate Analysis ===\n")
    print("Loading data...")

    # Load heart rate data
    hr = pd.read_csv(hr_file)

    # Convert dates and numeric values
    hr['start_date'] = pd.to_datetime(hr['start_date'])
    hr['value'] = pd.to_numeric(hr['value'], errors='coerce')

    # Remove invalid readings
    hr = hr[(hr['value'] > 30) & (hr['value'] < 250)]

    print(f"Total readings: {len(hr):,}")
    print(f"Date range: {hr['start_date'].min().date()} to {hr['start_date'].max().date()}")
    print()

    # Overall statistics
    print("=== Overall Statistics ===")
    print(f"Average heart rate: {hr['value'].mean():.1f} bpm")
    print(f"Median: {hr['value'].median():.1f} bpm")
    print(f"Min: {hr['value'].min():.0f} bpm")
    print(f"Max: {hr['value'].max():.0f} bpm")
    print(f"Std dev: {hr['value'].std():.1f} bpm")
    print()

    # By source
    print("=== By Source ===")
    source_stats = hr.groupby('source_name')['value'].agg(['count', 'mean'])
    source_stats.columns = ['Readings', 'Avg BPM']
    source_stats = source_stats.sort_values('Readings', ascending=False)
    for source, row in source_stats.iterrows():
        print(f"{source:<30} {row['Readings']:>10,} readings, avg {row['Avg BPM']:>5.1f} bpm")
    print()

    # By year
    print("=== By Year ===")
    hr['year'] = hr['start_date'].dt.year
    yearly_stats = hr.groupby('year')['value'].agg(['count', 'mean'])
    yearly_stats.columns = ['Readings', 'Avg BPM']
    for year, row in yearly_stats.iterrows():
        print(f"{year}: {row['Readings']:>10,} readings, avg {row['Avg BPM']:>5.1f} bpm")
    print()

    # By hour of day
    print("=== By Hour of Day ===")
    hr['hour'] = hr['start_date'].dt.hour
    hourly_stats = hr.groupby('hour')['value'].agg(['count', 'mean'])
    hourly_stats.columns = ['Readings', 'Avg BPM']
    print("Hour    Readings      Avg BPM")
    print("-" * 35)
    for hour, row in hourly_stats.iterrows():
        bar = '█' * int(row['Avg BPM'] / 5)
        print(f"{hour:02d}:00  {row['Readings']:>8,}   {row['Avg BPM']:>5.1f} {bar}")
    print()

    # Recent data (last 30 days)
    cutoff_date = hr['start_date'].max() - pd.Timedelta(days=30)
    recent = hr[hr['start_date'] >= cutoff_date]

    if len(recent) > 0:
        print("=== Last 30 Days ===")
        print(f"Readings: {len(recent):,}")
        print(f"Average: {recent['value'].mean():.1f} bpm")
        print(f"Min: {recent['value'].min():.0f} bpm")
        print(f"Max: {recent['value'].max():.0f} bpm")
        print()

        # Daily averages for last 30 days
        recent['date'] = recent['start_date'].dt.date
        daily_avg = recent.groupby('date')['value'].mean().tail(7)

        print("Last 7 days (daily average):")
        for date, avg_hr in daily_avg.items():
            print(f"  {date}: {avg_hr:.1f} bpm")

    print("\n✓ Analysis complete!")


if __name__ == '__main__':
    main()
