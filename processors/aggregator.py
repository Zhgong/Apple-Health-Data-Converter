"""Data aggregation engine for health metrics."""

import pandas as pd
from pathlib import Path
from collections import defaultdict
from datetime import datetime, timedelta
import os
from typing import Dict, Optional


class HealthDataAggregator:
    """Aggregate health data by day, week, and month."""

    def __init__(self, input_dir, output_dir):
        """Initialize aggregator.

        Args:
            input_dir: Directory containing raw CSV files
            output_dir: Directory for aggregated output
        """
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)

        # Metrics to aggregate
        self.numeric_metrics = [
            'heart_rate',
            'step_count',
            'active_energy_burned',
            'basal_energy_burned',
            'distance_walking_running',
            'flights_climbed',
            'respiratory_rate',
            'walking_speed',
            'walking_step_length',
            'apple_exercise_time',
            'apple_stand_time',
            'resting_heart_rate',
            'heart_rate_variability_s_d_n_n',
        ]

    def aggregate_all(self):
        """Aggregate all metrics at all levels."""
        print("=== Health Data Aggregation ===\n")

        # Create output directories
        for level in ['daily', 'weekly', 'monthly']:
            for fmt in ['csv', 'json']:
                os.makedirs(self.output_dir / level / fmt, exist_ok=True)

        stats: Dict[str, Dict[str, int]] = {
            'daily': {},
            'weekly': {},
            'monthly': {}
        }

        # Process each metric
        for metric in self.numeric_metrics:
            metric_file = self.input_dir / f"{metric}.csv"

            if not metric_file.exists():
                print(f"⊘ {metric}: file not found, skipping")
                continue

            print(f"Processing {metric}...")

            try:
                # Generate daily aggregates
                daily_df = self.aggregate_daily(metric_file, metric)
                if daily_df is not None and len(daily_df) > 0:
                    # Save daily
                    daily_csv = self.output_dir / 'daily' / 'csv' / f"{metric}_daily.csv"
                    daily_df.to_csv(daily_csv, index=False)
                    stats['daily'][metric] = len(daily_df)

                    # Generate weekly aggregates
                    weekly_df = self.aggregate_weekly(daily_df)
                    if len(weekly_df) > 0:
                        weekly_csv = self.output_dir / 'weekly' / 'csv' / f"{metric}_weekly.csv"
                        weekly_df.to_csv(weekly_csv, index=False)
                        stats['weekly'][metric] = len(weekly_df)

                    # Generate monthly aggregates
                    monthly_df = self.aggregate_monthly(daily_df)
                    if len(monthly_df) > 0:
                        monthly_csv = self.output_dir / 'monthly' / 'csv' / f"{metric}_monthly.csv"
                        monthly_df.to_csv(monthly_csv, index=False)
                        stats['monthly'][metric] = len(monthly_df)

                    print(f"  ✓ Daily: {len(daily_df)} days, Weekly: {len(weekly_df)} weeks, Monthly: {len(monthly_df)} months")

            except Exception as e:
                print(f"  ✗ Error: {e}")
                continue

        return stats

    def aggregate_daily(self, csv_file, metric_name):
        """Aggregate a metric to daily statistics.

        Args:
            csv_file: Path to raw CSV file
            metric_name: Name of the metric

        Returns:
            DataFrame with daily aggregates
        """
        # Read data
        df = pd.read_csv(csv_file)

        if 'start_date' not in df.columns or 'value' not in df.columns:
            return None

        # Parse dates and values
        df['start_date'] = pd.to_datetime(df['start_date'])
        df['value'] = pd.to_numeric(df['value'], errors='coerce')

        # Remove invalid values
        df = df[df['value'].notna()]

        if len(df) == 0:
            return None

        # Extract date (without time)
        df['date'] = df['start_date'].dt.date

        # Aggregate by date
        daily = df.groupby('date').agg({
            'value': ['sum', 'mean', 'min', 'max', 'count'],
            'start_date': ['min', 'max']
        }).reset_index()

        # Flatten column names
        daily.columns = [
            'date',
            'total',
            'average',
            'min',
            'max',
            'count',
            'first_recorded',
            'last_recorded'
        ]

        # Format dates
        daily['first_recorded'] = pd.to_datetime(daily['first_recorded']).dt.strftime('%Y-%m-%d %H:%M:%S')
        daily['last_recorded'] = pd.to_datetime(daily['last_recorded']).dt.strftime('%Y-%m-%d %H:%M:%S')

        # Round numeric values
        daily['average'] = daily['average'].round(2)
        daily['total'] = daily['total'].round(2)
        daily['min'] = daily['min'].round(2)
        daily['max'] = daily['max'].round(2)

        return daily

    def aggregate_weekly(self, daily_df):
        """Aggregate daily data to weekly statistics.

        Args:
            daily_df: DataFrame with daily aggregates

        Returns:
            DataFrame with weekly aggregates
        """
        if daily_df is None or len(daily_df) == 0:
            return pd.DataFrame()

        # Convert date to datetime
        daily_df = daily_df.copy()
        daily_df['date'] = pd.to_datetime(daily_df['date'])

        # Add week number
        daily_df['year'] = daily_df['date'].dt.isocalendar().year
        daily_df['week'] = daily_df['date'].dt.isocalendar().week

        # Aggregate by week
        weekly = daily_df.groupby(['year', 'week']).agg({
            'total': 'sum',
            'average': 'mean',
            'min': 'min',
            'max': 'max',
            'count': 'sum',
            'date': ['min', 'max']
        }).reset_index()

        # Flatten columns
        weekly.columns = [
            'year',
            'week',
            'total',
            'average',
            'min',
            'max',
            'count',
            'week_start',
            'week_end'
        ]

        # Round values
        weekly['average'] = weekly['average'].round(2)
        weekly['total'] = weekly['total'].round(2)
        weekly['min'] = weekly['min'].round(2)
        weekly['max'] = weekly['max'].round(2)

        return weekly

    def aggregate_monthly(self, daily_df):
        """Aggregate daily data to monthly statistics.

        Args:
            daily_df: DataFrame with daily aggregates

        Returns:
            DataFrame with monthly aggregates
        """
        if daily_df is None or len(daily_df) == 0:
            return pd.DataFrame()

        # Convert date to datetime
        daily_df = daily_df.copy()
        daily_df['date'] = pd.to_datetime(daily_df['date'])

        # Add year and month
        daily_df['year'] = daily_df['date'].dt.year
        daily_df['month'] = daily_df['date'].dt.month

        # Aggregate by month
        monthly = daily_df.groupby(['year', 'month']).agg({
            'total': 'sum',
            'average': 'mean',
            'min': 'min',
            'max': 'max',
            'count': 'sum',
            'date': ['min', 'max']
        }).reset_index()

        # Flatten columns
        monthly.columns = [
            'year',
            'month',
            'total',
            'average',
            'min',
            'max',
            'count',
            'month_start',
            'month_end'
        ]

        # Round values
        monthly['average'] = monthly['average'].round(2)
        monthly['total'] = monthly['total'].round(2)
        monthly['min'] = monthly['min'].round(2)
        monthly['max'] = monthly['max'].round(2)

        return monthly


def main():
    """Run aggregation from command line."""
    import sys

    input_dir = sys.argv[1] if len(sys.argv) > 1 else 'converted_data/raw/csv/records'
    output_dir = sys.argv[2] if len(sys.argv) > 2 else 'converted_data/aggregated'

    aggregator = HealthDataAggregator(input_dir, output_dir)
    stats = aggregator.aggregate_all()

    print("\n=== Aggregation Summary ===")
    for level in ['daily', 'weekly', 'monthly']:
        print(f"\n{level.title()}:")
        for metric, count in stats[level].items():
            print(f"  {metric}: {count} records")

    print("\n✓ Aggregation complete!")


if __name__ == '__main__':
    main()
