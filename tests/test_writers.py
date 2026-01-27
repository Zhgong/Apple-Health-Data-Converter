"""Tests for data writers."""

import pytest
import os
import csv
import sys

# Add parent directory to path to import modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from writers.csv_writer import CSVWriter


class TestCSVWriter:
    """Test CSVWriter functionality."""

    def test_init(self, temp_dir):
        """Test CSVWriter initialization."""
        writer = CSVWriter(temp_dir, batch_size=1000)

        assert writer.output_dir == temp_dir
        assert writer.batch_size == 1000
        assert isinstance(writer.batches, dict)
        assert isinstance(writer.record_counts, dict)

    def test_add_record_to_buffer(self, temp_dir):
        """Test adding records to buffer."""
        writer = CSVWriter(temp_dir, batch_size=10000)

        record = {'type': 'heart_rate', 'value': '72', 'unit': 'count/min'}
        writer.add_record('heart_rate', record)

        assert len(writer.batches['heart_rate']) == 1
        assert writer.batches['heart_rate'][0] == record

    def test_flush_creates_csv_file(self, temp_dir):
        """Test that flush creates CSV file."""
        writer = CSVWriter(temp_dir, batch_size=10000)

        record = {
            'type': 'heart_rate',
            'value': '72',
            'unit': 'count/min',
            'start_date': '2019-01-12',
        }
        writer.add_record('heart_rate', record)
        writer.flush_batch('heart_rate')

        csv_file = os.path.join(temp_dir, 'heart_rate.csv')
        assert os.path.exists(csv_file)

        writer.close()

    def test_csv_file_format(self, temp_dir):
        """Test CSV file has correct format."""
        writer = CSVWriter(temp_dir, batch_size=10000)

        record = {
            'type': 'heart_rate',
            'value': '72',
            'unit': 'count/min',
            'start_date': '2019-01-12'
        }
        writer.add_record('heart_rate', record)
        writer.close()

        csv_file = os.path.join(temp_dir, 'heart_rate.csv')
        with open(csv_file, 'r') as f:
            reader = csv.DictReader(f)
            rows = list(reader)

            assert len(rows) == 1
            assert 'value' in rows[0]
            assert rows[0]['value'] == '72'
            assert rows[0]['unit'] == 'count/min'

    def test_batch_writing(self, temp_dir):
        """Test batch writing with multiple records."""
        writer = CSVWriter(temp_dir, batch_size=10000)

        for i in range(100):
            record = {
                'type': 'test_metric',
                'value': str(i),
                'start_date': f'2019-01-{(i % 28) + 1:02d}'
            }
            writer.add_record('test_metric', record)

        writer.close()

        csv_file = os.path.join(temp_dir, 'test_metric.csv')
        assert os.path.exists(csv_file)

        # Verify all records were written
        with open(csv_file, 'r') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            assert len(rows) == 100

    def test_auto_flush_on_batch_size(self, temp_dir):
        """Test automatic flushing when batch size is reached."""
        writer = CSVWriter(temp_dir, batch_size=10)

        for i in range(15):
            record = {
                'type': 'test_metric',
                'value': str(i),
            }
            writer.add_record('test_metric', record)

        # Batch should have been flushed once (10 records) and have 5 remaining
        assert len(writer.batches['test_metric']) == 5
        assert writer.record_counts['test_metric'] == 10

        writer.close()

        # After close, all records should be written
        assert writer.record_counts['test_metric'] == 15

    def test_multiple_record_types(self, temp_dir):
        """Test writing multiple record types to different files."""
        writer = CSVWriter(temp_dir, batch_size=10000)

        heart_rate_record = {'type': 'heart_rate', 'value': '72', 'unit': 'count/min'}
        step_count_record = {'type': 'step_count', 'value': '1000', 'unit': 'count'}

        writer.add_record('heart_rate', heart_rate_record)
        writer.add_record('step_count', step_count_record)
        writer.close()

        # Verify both files were created
        assert os.path.exists(os.path.join(temp_dir, 'heart_rate.csv'))
        assert os.path.exists(os.path.join(temp_dir, 'step_count.csv'))

    def test_get_stats(self, temp_dir):
        """Test getting statistics."""
        writer = CSVWriter(temp_dir, batch_size=10000)

        for i in range(10):
            writer.add_record('heart_rate', {'value': str(i)})
        for i in range(5):
            writer.add_record('step_count', {'value': str(i)})

        writer.close()

        stats = writer.get_stats()
        assert stats['heart_rate'] == 10
        assert stats['step_count'] == 5

    def test_context_manager(self, temp_dir):
        """Test using CSVWriter as context manager."""
        with CSVWriter(temp_dir, batch_size=10000) as writer:
            record = {'type': 'heart_rate', 'value': '72'}
            writer.add_record('heart_rate', record)

        # File should be closed and written
        csv_file = os.path.join(temp_dir, 'heart_rate.csv')
        assert os.path.exists(csv_file)

    def test_flatten_record_removes_metadata(self, temp_dir):
        """Test that metadata is removed when flattening records."""
        writer = CSVWriter(temp_dir, batch_size=10000)

        record = {
            'type': 'heart_rate',
            'value': '72',
            'metadata': {'key1': 'value1', 'key2': 'value2'}
        }
        writer.add_record('heart_rate', record)
        writer.close()

        csv_file = os.path.join(temp_dir, 'heart_rate.csv')
        with open(csv_file, 'r') as f:
            reader = csv.DictReader(f)
            rows = list(reader)

            # Metadata should not be in CSV
            assert 'metadata' not in rows[0]
            assert rows[0]['value'] == '72'

    def test_fieldnames_ordering(self, temp_dir):
        """Test that field names are ordered correctly."""
        writer = CSVWriter(temp_dir, batch_size=10000)

        record = {
            'type': 'heart_rate',
            'source_name': 'Apple Watch',
            'unit': 'count/min',
            'value': '72',
            'creation_date': '2019-01-12',
            'start_date': '2019-01-12',
            'end_date': '2019-01-12',
        }
        writer.add_record('heart_rate', record)
        writer.close()

        csv_file = os.path.join(temp_dir, 'heart_rate.csv')
        with open(csv_file, 'r') as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames

            # Verify type comes before other fields
            assert fieldnames[0] == 'type'
            assert 'source_name' in fieldnames
            assert 'value' in fieldnames

    def test_empty_batch_flush(self, temp_dir):
        """Test flushing an empty batch does nothing."""
        writer = CSVWriter(temp_dir, batch_size=10000)

        # Flush empty batch should not error
        writer.flush_batch('nonexistent_type')

        # No file should be created
        csv_file = os.path.join(temp_dir, 'nonexistent_type.csv')
        assert not os.path.exists(csv_file)

    def test_flush_all(self, temp_dir):
        """Test flushing all batches."""
        writer = CSVWriter(temp_dir, batch_size=10000)

        writer.add_record('heart_rate', {'value': '72'})
        writer.add_record('step_count', {'value': '1000'})

        # Neither should be flushed yet
        assert len(writer.batches['heart_rate']) == 1
        assert len(writer.batches['step_count']) == 1

        writer.flush_all()

        # Both batches should be empty now
        assert len(writer.batches['heart_rate']) == 0
        assert len(writer.batches['step_count']) == 0

        # Both files should exist
        assert os.path.exists(os.path.join(temp_dir, 'heart_rate.csv'))
        assert os.path.exists(os.path.join(temp_dir, 'step_count.csv'))

        writer.close()

    def test_record_count_accuracy(self, temp_dir):
        """Test that record counts are accurate."""
        writer = CSVWriter(temp_dir, batch_size=5)

        # Add 12 records (will trigger 2 auto-flushes of 5, leaving 2)
        for i in range(12):
            writer.add_record('test_metric', {'value': str(i)})

        assert writer.record_counts['test_metric'] == 10  # 2 batches of 5

        writer.close()

        assert writer.record_counts['test_metric'] == 12  # All records
