"""Tests for utility functions."""

import pytest
import sys
import os

# Add parent directory to path to import modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.validation import validate_record, validate_date_format, sanitize_filename
from utils.progress_tracker import ProgressTracker, MultiProgressTracker


class TestValidation:
    """Test validation utility functions."""

    def test_validate_record_valid(self):
        """Test validating a valid record."""
        record = {
            'type': 'HKQuantityTypeIdentifierHeartRate',
            'value': '72',
            'startDate': '2019-01-12 17:10:44 -0800'
        }

        is_valid, error = validate_record(record)
        assert is_valid is True
        assert error is None

    def test_validate_record_missing_type(self):
        """Test validating record missing type field."""
        record = {
            'value': '72',
            'startDate': '2019-01-12'
        }

        is_valid, error = validate_record(record)
        assert is_valid is False
        assert 'type' in error

    def test_validate_record_missing_value(self):
        """Test validating record missing value field."""
        record = {
            'type': 'HKQuantityTypeIdentifierHeartRate',
            'startDate': '2019-01-12'
        }

        is_valid, error = validate_record(record)
        assert is_valid is False
        assert 'value' in error

    def test_validate_record_missing_start_date(self):
        """Test validating record missing startDate field."""
        record = {
            'type': 'HKQuantityTypeIdentifierHeartRate',
            'value': '72'
        }

        is_valid, error = validate_record(record)
        assert is_valid is False
        assert 'startDate' in error

    def test_validate_date_format_valid_iso(self):
        """Test validating a valid ISO date."""
        assert validate_date_format('2019-01-12T17:10:44+00:00') is True
        assert validate_date_format('2019-01-12T17:10:44Z') is True
        assert validate_date_format('2019-01-12T17:10:44') is True

    def test_validate_date_format_invalid(self):
        """Test validating an invalid date."""
        assert validate_date_format('invalid-date') is False
        assert validate_date_format('2019-13-45') is False
        assert validate_date_format('') is False

    def test_sanitize_filename_quantity_type(self):
        """Test sanitizing HKQuantityTypeIdentifier names."""
        assert sanitize_filename('HKQuantityTypeIdentifierHeartRate') == 'heart_rate'
        assert sanitize_filename('HKQuantityTypeIdentifierStepCount') == 'step_count'

    def test_sanitize_filename_category_type(self):
        """Test sanitizing HKCategoryTypeIdentifier names."""
        assert sanitize_filename('HKCategoryTypeIdentifierSleepAnalysis') == 'sleep_analysis'

    def test_sanitize_filename_no_prefix(self):
        """Test sanitizing names without HK prefix."""
        assert sanitize_filename('CustomMetric') == 'custom_metric'
        assert sanitize_filename('testName') == 'test_name'

    def test_sanitize_filename_already_lowercase(self):
        """Test sanitizing already lowercase names."""
        assert sanitize_filename('test') == 'test'
        assert sanitize_filename('somename') == 'somename'


class TestProgressTracker:
    """Test ProgressTracker functionality."""

    def test_init(self):
        """Test ProgressTracker initialization."""
        tracker = ProgressTracker(total_size_bytes=1000, description="Test")

        assert tracker.total_size_bytes == 1000
        assert tracker.description == "Test"
        assert tracker.records_processed == 0
        assert tracker.progress_bar is None

    def test_init_default_description(self):
        """Test ProgressTracker with default description."""
        tracker = ProgressTracker()

        assert tracker.description == "Processing"

    def test_get_memory_mb(self):
        """Test getting memory usage."""
        tracker = ProgressTracker()
        memory = tracker.get_memory_mb()

        assert isinstance(memory, float)
        assert memory > 0

    def test_get_memory_delta_mb(self):
        """Test getting memory delta."""
        tracker = ProgressTracker()
        delta = tracker.get_memory_delta_mb()

        assert isinstance(delta, float)
        # Delta should be close to 0 at initialization
        assert abs(delta) < 100  # Within 100 MB

    def test_start_progress_bar(self):
        """Test starting progress bar."""
        tracker = ProgressTracker()
        tracker.start(total=100)

        assert tracker.progress_bar is not None
        tracker.close()

    def test_update_progress(self):
        """Test updating progress."""
        tracker = ProgressTracker()
        tracker.start(total=100)
        tracker.update(10)

        # Progress bar should be updated (can't easily test tqdm internals)
        assert tracker.progress_bar is not None
        tracker.close()

    def test_close_progress_bar(self):
        """Test closing progress bar."""
        tracker = ProgressTracker()
        tracker.start(total=100)
        tracker.close()

        # Progress bar should still exist but be closed
        assert tracker.progress_bar is not None


class TestMultiProgressTracker:
    """Test MultiProgressTracker functionality."""

    def test_init(self):
        """Test MultiProgressTracker initialization."""
        tracker = MultiProgressTracker()

        assert isinstance(tracker.trackers, dict)
        assert isinstance(tracker.counters, dict)
        assert len(tracker.trackers) == 0
        assert len(tracker.counters) == 0

    def test_add_tracker(self):
        """Test adding a tracker."""
        tracker = MultiProgressTracker()
        tracker.add_tracker('records', 'Health Records')

        assert 'records' in tracker.trackers
        assert tracker.trackers['records'] == 'Health Records'
        assert tracker.counters['records'] == 0

    def test_increment(self):
        """Test incrementing a counter."""
        tracker = MultiProgressTracker()
        tracker.add_tracker('records', 'Health Records')

        tracker.increment('records')
        assert tracker.counters['records'] == 1

        tracker.increment('records', 5)
        assert tracker.counters['records'] == 6

    def test_increment_new_counter(self):
        """Test incrementing a counter that wasn't explicitly added."""
        tracker = MultiProgressTracker()

        tracker.increment('new_counter')
        assert tracker.counters['new_counter'] == 1

    def test_get_stats(self):
        """Test getting statistics."""
        tracker = MultiProgressTracker()
        tracker.add_tracker('records', 'Health Records')
        tracker.add_tracker('workouts', 'Workouts')

        tracker.increment('records', 100)
        tracker.increment('workouts', 50)

        stats = tracker.get_stats()
        assert stats['records'] == 100
        assert stats['workouts'] == 50

    def test_get_stats_is_copy(self):
        """Test that get_stats returns a copy."""
        tracker = MultiProgressTracker()
        tracker.increment('records', 10)

        stats = tracker.get_stats()
        stats['records'] = 999

        # Original should not be modified
        assert tracker.counters['records'] == 10

    def test_print_summary(self, capsys):
        """Test printing summary."""
        tracker = MultiProgressTracker()
        tracker.add_tracker('records', 'Health Records')
        tracker.add_tracker('workouts', 'Workouts')

        tracker.increment('records', 100)
        tracker.increment('workouts', 50)

        tracker.print_summary()

        captured = capsys.readouterr()
        assert 'Processing Summary' in captured.out
        assert 'Health Records: 100' in captured.out
        assert 'Workouts: 50' in captured.out
