#!/usr/bin/env python3
"""View and analyze aggregated health data."""

import pandas as pd
from pathlib import Path
import sys


def main():
    """View aggregated data."""

    if len(sys.argv) < 2:
        print("Usage: python view_aggregates.py <metric> [level]")
        print("\nExamples:")
        print("  python view_aggregates.py heart_rate")
        print("  python view_aggregates.py step_count daily")
        print("  python view_aggregates.py heart_rate monthly")
        print("\nLevels: daily, weekly, monthly (default: all)")
        print("\nAvailable metrics:")
        print("  heart_rate, step_count, active_energy_burned,")
        print("  distance_walking_running, flights_climbed, etc.")
        return

    metric = sys.argv[1]
    level = sys.argv[2] if len(sys.argv) > 2 else None

    levels = [level] if level else ['daily', 'weekly', 'monthly']

    for lvl in levels:
        file_path = Path(f'converted_data/aggregated/{lvl}/csv/{metric}_{lvl}.csv')

        if not file_path.exists():
            print(f"⊘ {lvl.title()}: file not found")
            continue

        print(f"\n{'='*60}")
        print(f"{metric.replace('_', ' ').title()} - {lvl.title()}")
        print('='*60)

        df = pd.read_csv(file_path)

        # Basic stats
        print(f"\nRecords: {len(df)}")

        if lvl == 'daily':
            print(f"Date range: {df['date'].min()} to {df['date'].max()}")
        elif lvl == 'weekly':
            print(f"Week range: {df['year'].min()}-W{df['week'].min()} to {df['year'].max()}-W{df['week'].max()}")
        elif lvl == 'monthly':
            print(f"Month range: {df['year'].min()}-{df['month'].min():02d} to {df['year'].max()}-{df['month'].max():02d}")

        # Statistics
        print(f"\n=== Statistics ===")
        print(f"Total (sum): {df['total'].sum():,.2f}")
        print(f"Overall average: {df['average'].mean():.2f}")
        print(f"Min value: {df['min'].min():.2f}")
        print(f"Max value: {df['max'].max():.2f}")
        print(f"Total measurements: {df['count'].sum():,}")

        # Recent data
        print(f"\n=== Recent {lvl.title()} (Last 10) ===")
        recent = df.tail(10)

        if lvl == 'daily':
            print(f"{'Date':<12} {'Average':>10} {'Min':>8} {'Max':>8} {'Count':>8}")
            print('-' * 50)
            for _, row in recent.iterrows():
                print(f"{row['date']:<12} {row['average']:>10.1f} {row['min']:>8.1f} {row['max']:>8.1f} {row['count']:>8.0f}")

        elif lvl == 'weekly':
            print(f"{'Week':<12} {'Average':>10} {'Total':>10} {'Count':>8}")
            print('-' * 45)
            for _, row in recent.iterrows():
                week_label = f"{int(row['year'])}-W{int(row['week']):02d}"
                print(f"{week_label:<12} {row['average']:>10.1f} {row['total']:>10.1f} {row['count']:>8.0f}")

        elif lvl == 'monthly':
            print(f"{'Month':<12} {'Average':>10} {'Total':>12} {'Count':>8}")
            print('-' * 47)
            for _, row in recent.iterrows():
                month_label = f"{int(row['year'])}-{int(row['month']):02d}"
                print(f"{month_label:<12} {row['average']:>10.1f} {row['total']:>12.1f} {row['count']:>8.0f}")

        # Year-over-year comparison (for monthly)
        if lvl == 'monthly' and 'year' in df.columns:
            print(f"\n=== Year-over-Year Comparison ===")
            yearly = df.groupby('year').agg({
                'total': 'sum',
                'average': 'mean',
                'count': 'sum'
            }).reset_index()

            print(f"{'Year':<8} {'Total':>12} {'Avg':>10} {'Measurements':>12}")
            print('-' * 45)
            for _, row in yearly.iterrows():
                print(f"{int(row['year']):<8} {row['total']:>12.1f} {row['average']:>10.1f} {row['count']:>12.0f}")

    print("\n✓ Done!")


if __name__ == '__main__':
    main()
