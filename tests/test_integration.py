"""Integration tests for end-to-end workflows."""

import pytest
import os
import sys
from xml.etree import ElementTree as ET

# Add parent directory to path to import modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from parsers.record_parser import RecordParser
from parsers.workout_parser import WorkoutParser
from parsers.activity_parser import ActivitySummaryParser
from writers.csv_writer import CSVWriter


@pytest.mark.integration
class TestEndToEndConversion:
    """Test end-to-end conversion workflows."""

    def test_record_parsing_to_csv_workflow(self, sample_record_xml, temp_dir):
        """Test complete workflow from XML parsing to CSV output."""
        # Parse XML
        parser = RecordParser()
        element = ET.fromstring(sample_record_xml)
        record = parser.parse(element)

        # Write to CSV
        writer = CSVWriter(temp_dir, batch_size=10000)
        type_name = parser.normalize_type_name(record['type'])
        writer.add_record(type_name, record)
        writer.close()

        # Verify output
        csv_file = os.path.join(temp_dir, f'{type_name}.csv')
        assert os.path.exists(csv_file)

        # Verify parser counter
        assert parser.records_parsed == 1

        # Verify writer stats
        stats = writer.get_stats()
        assert stats[type_name] == 1

    def test_workout_parsing_to_csv_workflow(self, sample_workout_xml, temp_dir):
        """Test complete workflow for workout data."""
        # Parse XML
        parser = WorkoutParser()
        element = ET.fromstring(sample_workout_xml)
        workout = parser.parse(element)

        # Write to CSV
        writer = CSVWriter(temp_dir, batch_size=10000)
        type_name = parser.normalize_type_name(workout['workout_activity_type'])
        writer.add_record(type_name, workout)
        writer.close()

        # Verify output
        csv_file = os.path.join(temp_dir, f'{type_name}.csv')
        assert os.path.exists(csv_file)

        # Verify parser counter
        assert parser.workouts_parsed == 1

    def test_activity_parsing_to_csv_workflow(self, sample_activity_xml, temp_dir):
        """Test complete workflow for activity summary data."""
        # Parse XML
        parser = ActivitySummaryParser()
        element = ET.fromstring(sample_activity_xml)
        activity = parser.parse(element)

        # Write to CSV
        writer = CSVWriter(temp_dir, batch_size=10000)
        writer.add_record('activity_summary', activity)
        writer.close()

        # Verify output
        csv_file = os.path.join(temp_dir, 'activity_summary.csv')
        assert os.path.exists(csv_file)

        # Verify parser counter
        assert parser.activities_parsed == 1

    def test_multiple_records_batch_processing(self, temp_dir):
        """Test processing multiple records with batching."""
        parser = RecordParser()
        writer = CSVWriter(temp_dir, batch_size=5)

        # Create multiple record XMLs
        for i in range(10):
            xml = f'''
            <Record type="HKQuantityTypeIdentifierHeartRate"
                    sourceName="Apple Watch"
                    unit="count/min"
                    value="{60 + i}"
                    startDate="2019-01-12 17:{i:02d}:00 -0800"
                    endDate="2019-01-12 17:{i:02d}:00 -0800">
            </Record>
            '''
            element = ET.fromstring(xml)
            record = parser.parse(element)
            type_name = parser.normalize_type_name(record['type'])
            writer.add_record(type_name, record)

        writer.close()

        # Verify all records were processed
        assert parser.records_parsed == 10
        stats = writer.get_stats()
        assert stats['heart_rate'] == 10

    def test_mixed_record_types_workflow(self, temp_dir):
        """Test processing multiple record types in one session."""
        parser = RecordParser()
        writer = CSVWriter(temp_dir, batch_size=10000)

        # Different record types
        record_types = [
            ('HKQuantityTypeIdentifierHeartRate', '72', 'count/min'),
            ('HKQuantityTypeIdentifierStepCount', '1000', 'count'),
            ('HKQuantityTypeIdentifierDistanceWalkingRunning', '5.2', 'km'),
        ]

        for record_type, value, unit in record_types:
            xml = f'''
            <Record type="{record_type}"
                    sourceName="iPhone"
                    unit="{unit}"
                    value="{value}"
                    startDate="2019-01-12 17:10:00 -0800"
                    endDate="2019-01-12 17:10:00 -0800">
            </Record>
            '''
            element = ET.fromstring(xml)
            record = parser.parse(element)
            type_name = parser.normalize_type_name(record['type'])
            writer.add_record(type_name, record)

        writer.close()

        # Verify separate files were created
        assert os.path.exists(os.path.join(temp_dir, 'heart_rate.csv'))
        assert os.path.exists(os.path.join(temp_dir, 'step_count.csv'))
        assert os.path.exists(os.path.join(temp_dir, 'distance_walking_running.csv'))

        # Verify counts
        assert parser.records_parsed == 3
        stats = writer.get_stats()
        assert len(stats) == 3

    def test_parser_writer_memory_efficiency(self, temp_dir):
        """Test that parser and writer handle larger batches efficiently."""
        parser = RecordParser()
        writer = CSVWriter(temp_dir, batch_size=100)

        # Process 500 records
        for i in range(500):
            xml = f'''
            <Record type="HKQuantityTypeIdentifierHeartRate"
                    value="{60 + (i % 40)}"
                    unit="count/min"
                    startDate="2019-01-12 17:10:00 -0800"
                    endDate="2019-01-12 17:10:00 -0800">
            </Record>
            '''
            element = ET.fromstring(xml)
            record = parser.parse(element)
            type_name = parser.normalize_type_name(record['type'])
            writer.add_record(type_name, record)

        writer.close()

        # Verify all records processed
        assert parser.records_parsed == 500
        stats = writer.get_stats()
        assert stats['heart_rate'] == 500
