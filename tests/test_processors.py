"""Tests for data processors."""

import pytest
import pandas as pd
import sys
import os
from pathlib import Path

# Add parent directory to path to import modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from processors.aggregator import HealthDataAggregator


class TestHealthDataAggregator:
    """Test HealthDataAggregator functionality."""

    def test_init(self, temp_dir):
        """Test aggregator initialization."""
        input_dir = os.path.join(temp_dir, 'input')
        output_dir = os.path.join(temp_dir, 'output')
        os.makedirs(input_dir, exist_ok=True)

        aggregator = HealthDataAggregator(input_dir, output_dir)

        assert aggregator.input_dir == Path(input_dir)
        assert aggregator.output_dir == Path(output_dir)
        assert isinstance(aggregator.numeric_metrics, list)
        assert len(aggregator.numeric_metrics) > 0

    def test_numeric_metrics_list(self, temp_dir):
        """Test that numeric metrics list is populated."""
        input_dir = os.path.join(temp_dir, 'input')
        output_dir = os.path.join(temp_dir, 'output')
        os.makedirs(input_dir, exist_ok=True)

        aggregator = HealthDataAggregator(input_dir, output_dir)

        # Check some expected metrics
        assert 'heart_rate' in aggregator.numeric_metrics
        assert 'step_count' in aggregator.numeric_metrics
        assert 'active_energy_burned' in aggregator.numeric_metrics

    def test_aggregate_daily_basic(self, temp_dir):
        """Test basic daily aggregation."""
        input_dir = os.path.join(temp_dir, 'input')
        output_dir = os.path.join(temp_dir, 'output')
        os.makedirs(input_dir, exist_ok=True)

        # Create sample CSV data
        csv_file = os.path.join(input_dir, 'heart_rate.csv')
        df = pd.DataFrame({
            'start_date': [
                '2019-01-12 10:00:00',
                '2019-01-12 14:00:00',
                '2019-01-13 10:00:00',
            ],
            'value': [72, 75, 70]
        })
        df.to_csv(csv_file, index=False)

        aggregator = HealthDataAggregator(input_dir, output_dir)
        daily_df = aggregator.aggregate_daily(Path(csv_file), 'heart_rate')

        assert daily_df is not None
        assert len(daily_df) == 2  # Two days of data
        assert 'date' in daily_df.columns
        assert 'total' in daily_df.columns
        assert 'average' in daily_df.columns
        assert 'min' in daily_df.columns
        assert 'max' in daily_df.columns
        assert 'count' in daily_df.columns

    def test_aggregate_daily_statistics(self, temp_dir):
        """Test daily aggregation statistics calculation."""
        input_dir = os.path.join(temp_dir, 'input')
        output_dir = os.path.join(temp_dir, 'output')
        os.makedirs(input_dir, exist_ok=True)

        # Create sample CSV data with known values
        csv_file = os.path.join(input_dir, 'heart_rate.csv')
        df = pd.DataFrame({
            'start_date': [
                '2019-01-12 10:00:00',
                '2019-01-12 14:00:00',
                '2019-01-12 18:00:00',
            ],
            'value': [60, 80, 70]
        })
        df.to_csv(csv_file, index=False)

        aggregator = HealthDataAggregator(input_dir, output_dir)
        daily_df = aggregator.aggregate_daily(Path(csv_file), 'heart_rate')

        assert len(daily_df) == 1  # One day
        assert daily_df.iloc[0]['count'] == 3
        assert daily_df.iloc[0]['min'] == 60
        assert daily_df.iloc[0]['max'] == 80
        assert daily_df.iloc[0]['average'] == 70.0
        assert daily_df.iloc[0]['total'] == 210.0

    def test_aggregate_daily_missing_columns(self, temp_dir):
        """Test daily aggregation with missing required columns."""
        input_dir = os.path.join(temp_dir, 'input')
        output_dir = os.path.join(temp_dir, 'output')
        os.makedirs(input_dir, exist_ok=True)

        # Create CSV without required columns
        csv_file = os.path.join(input_dir, 'invalid.csv')
        df = pd.DataFrame({
            'some_column': [1, 2, 3]
        })
        df.to_csv(csv_file, index=False)

        aggregator = HealthDataAggregator(input_dir, output_dir)
        daily_df = aggregator.aggregate_daily(Path(csv_file), 'invalid')

        assert daily_df is None

    def test_aggregate_daily_invalid_values(self, temp_dir):
        """Test daily aggregation with invalid numeric values."""
        input_dir = os.path.join(temp_dir, 'input')
        output_dir = os.path.join(temp_dir, 'output')
        os.makedirs(input_dir, exist_ok=True)

        # Create CSV with some invalid values
        csv_file = os.path.join(input_dir, 'heart_rate.csv')
        df = pd.DataFrame({
            'start_date': [
                '2019-01-12 10:00:00',
                '2019-01-12 14:00:00',
            ],
            'value': ['72', 'invalid']  # One invalid value
        })
        df.to_csv(csv_file, index=False)

        aggregator = HealthDataAggregator(input_dir, output_dir)
        daily_df = aggregator.aggregate_daily(Path(csv_file), 'heart_rate')

        # Should filter out invalid values
        assert daily_df is not None
        assert len(daily_df) == 1
        assert daily_df.iloc[0]['count'] == 1

    def test_aggregate_weekly(self, temp_dir):
        """Test weekly aggregation."""
        input_dir = os.path.join(temp_dir, 'input')
        output_dir = os.path.join(temp_dir, 'output')
        os.makedirs(input_dir, exist_ok=True)

        # Create daily data spanning multiple weeks
        daily_df = pd.DataFrame({
            'date': pd.date_range('2019-01-01', periods=14, freq='D'),
            'total': [100] * 14,
            'average': [50] * 14,
            'min': [40] * 14,
            'max': [60] * 14,
            'count': [10] * 14,
        })

        aggregator = HealthDataAggregator(input_dir, output_dir)
        weekly_df = aggregator.aggregate_weekly(daily_df)

        assert len(weekly_df) >= 2  # At least 2 weeks
        assert 'year' in weekly_df.columns
        assert 'week' in weekly_df.columns
        assert 'total' in weekly_df.columns
        assert 'average' in weekly_df.columns

    def test_aggregate_weekly_empty_input(self, temp_dir):
        """Test weekly aggregation with empty input."""
        input_dir = os.path.join(temp_dir, 'input')
        output_dir = os.path.join(temp_dir, 'output')
        os.makedirs(input_dir, exist_ok=True)

        aggregator = HealthDataAggregator(input_dir, output_dir)
        weekly_df = aggregator.aggregate_weekly(pd.DataFrame())

        assert len(weekly_df) == 0

    def test_aggregate_monthly(self, temp_dir):
        """Test monthly aggregation."""
        input_dir = os.path.join(temp_dir, 'input')
        output_dir = os.path.join(temp_dir, 'output')
        os.makedirs(input_dir, exist_ok=True)

        # Create daily data spanning multiple months
        daily_df = pd.DataFrame({
            'date': pd.date_range('2019-01-01', periods=60, freq='D'),
            'total': [100] * 60,
            'average': [50] * 60,
            'min': [40] * 60,
            'max': [60] * 60,
            'count': [10] * 60,
        })

        aggregator = HealthDataAggregator(input_dir, output_dir)
        monthly_df = aggregator.aggregate_monthly(daily_df)

        assert len(monthly_df) >= 2  # At least 2 months
        assert 'year' in monthly_df.columns
        assert 'month' in monthly_df.columns
        assert 'total' in monthly_df.columns
        assert 'average' in monthly_df.columns

    def test_aggregate_monthly_empty_input(self, temp_dir):
        """Test monthly aggregation with empty input."""
        input_dir = os.path.join(temp_dir, 'input')
        output_dir = os.path.join(temp_dir, 'output')
        os.makedirs(input_dir, exist_ok=True)

        aggregator = HealthDataAggregator(input_dir, output_dir)
        monthly_df = aggregator.aggregate_monthly(pd.DataFrame())

        assert len(monthly_df) == 0

    def test_aggregate_all_missing_files(self, temp_dir):
        """Test aggregate_all with missing input files."""
        input_dir = os.path.join(temp_dir, 'input')
        output_dir = os.path.join(temp_dir, 'output')
        os.makedirs(input_dir, exist_ok=True)

        aggregator = HealthDataAggregator(input_dir, output_dir)

        # Should not error when files are missing
        stats = aggregator.aggregate_all()

        assert isinstance(stats, dict)
        assert 'daily' in stats
        assert 'weekly' in stats
        assert 'monthly' in stats
