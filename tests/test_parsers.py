"""Tests for XML parsers."""

import pytest
from xml.etree import ElementTree as ET
import sys
import os

# Add parent directory to path to import modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from parsers.record_parser import RecordParser
from parsers.workout_parser import WorkoutParser
from parsers.activity_parser import ActivitySummaryParser


class TestRecordParser:
    """Test RecordParser functionality."""

    def test_parse_basic_record(self, sample_record_xml):
        """Test parsing a basic health record."""
        parser = RecordParser()
        element = ET.fromstring(sample_record_xml)

        record = parser.parse(element)

        assert record['type'] == 'HKQuantityTypeIdentifierHeartRate'
        assert record['source_name'] == 'Apple Watch'
        assert record['unit'] == 'count/min'
        assert record['value'] == '72'
        assert 'start_date' in record
        assert 'end_date' in record
        assert 'creation_date' in record

    def test_normalize_type_name(self):
        """Test type name normalization."""
        parser = RecordParser()

        # Test heart rate normalization
        normalized = parser.normalize_type_name('HKQuantityTypeIdentifierHeartRate')
        assert normalized == 'heart_rate'

        # Test step count normalization
        normalized = parser.normalize_type_name('HKQuantityTypeIdentifierStepCount')
        assert normalized == 'step_count'

        # Test category type
        normalized = parser.normalize_type_name('HKCategoryTypeIdentifierSleepAnalysis')
        assert normalized == 'sleep_analysis'

    def test_parse_record_with_missing_fields(self):
        """Test parsing record with missing optional fields."""
        xml = '<Record type="TestType" sourceName="Test"/>'
        parser = RecordParser()
        element = ET.fromstring(xml)

        record = parser.parse(element)

        assert record['type'] == 'TestType'
        assert record['source_name'] == 'Test'
        assert record.get('value') == ''
        assert record.get('unit') == ''

    def test_parse_record_with_metadata(self, sample_record_xml):
        """Test parsing record with metadata entries."""
        parser = RecordParser()
        element = ET.fromstring(sample_record_xml)

        record = parser.parse(element)

        # Metadata should be extracted
        assert 'metadata' in record
        assert 'HKMetadataKeyHeartRateMotionContext' in record['metadata']
        assert record['metadata']['HKMetadataKeyHeartRateMotionContext'] == '0'

    def test_to_snake_case(self):
        """Test camelCase to snake_case conversion."""
        parser = RecordParser()

        assert parser.to_snake_case('sourceName') == 'source_name'
        assert parser.to_snake_case('creationDate') == 'creation_date'
        assert parser.to_snake_case('startDate') == 'start_date'
        assert parser.to_snake_case('type') == 'type'
        assert parser.to_snake_case('HKQuantityTypeIdentifier') == 'h_k_quantity_type_identifier'

    def test_get_record_type(self):
        """Test extracting record type from element."""
        parser = RecordParser()
        xml = '<Record type="HKQuantityTypeIdentifierStepCount"/>'
        element = ET.fromstring(xml)

        record_type = parser.get_record_type(element)
        assert record_type == 'HKQuantityTypeIdentifierStepCount'

    def test_records_parsed_counter(self, sample_record_xml):
        """Test that parser counts parsed records."""
        parser = RecordParser()
        assert parser.records_parsed == 0

        element = ET.fromstring(sample_record_xml)
        parser.parse(element)
        assert parser.records_parsed == 1

        parser.parse(element)
        assert parser.records_parsed == 2

    def test_parse_date(self):
        """Test date parsing to ISO format."""
        parser = RecordParser()

        # Test standard date format
        date_str = "2019-01-12 17:10:44 -0800"
        result = parser.parse_date(date_str)
        assert 'T' in result  # ISO format has T separator

        # Test invalid date
        invalid_date = "invalid-date"
        result = parser.parse_date(invalid_date)
        assert result == invalid_date  # Should return original on error


class TestWorkoutParser:
    """Test WorkoutParser functionality."""

    def test_parse_basic_workout(self, sample_workout_xml):
        """Test parsing a basic workout."""
        parser = WorkoutParser()
        element = ET.fromstring(sample_workout_xml)

        workout = parser.parse(element)

        assert workout['workout_activity_type'] == 'HKWorkoutActivityTypeCycling'
        assert workout['duration'] == '35.27'
        assert workout['duration_unit'] == 'min'
        assert workout['total_distance'] == '12.5'
        assert workout['total_distance_unit'] == 'km'
        assert workout['total_energy_burned'] == '342.958'
        assert workout['total_energy_burned_unit'] == 'kcal'
        assert workout['source_name'] == 'Apple Watch'

    def test_workout_counter_increments(self, sample_workout_xml):
        """Test that parser counts workouts."""
        parser = WorkoutParser()
        assert parser.workouts_parsed == 0

        element = ET.fromstring(sample_workout_xml)
        parser.parse(element)
        assert parser.workouts_parsed == 1

        parser.parse(element)
        assert parser.workouts_parsed == 2

    def test_normalize_workout_type_name(self):
        """Test workout type name normalization."""
        parser = WorkoutParser()

        normalized = parser.normalize_type_name('HKWorkoutActivityTypeCycling')
        assert normalized == 'cycling'

        normalized = parser.normalize_type_name('HKWorkoutActivityTypeRunning')
        assert normalized == 'running'

    def test_get_workout_type(self):
        """Test extracting workout type from element."""
        parser = WorkoutParser()
        xml = '<Workout workoutActivityType="HKWorkoutActivityTypeRunning"/>'
        element = ET.fromstring(xml)

        workout_type = parser.get_workout_type(element)
        assert workout_type == 'HKWorkoutActivityTypeRunning'

    def test_parse_workout_with_statistics(self):
        """Test parsing workout with statistics."""
        parser = WorkoutParser()
        xml = '''
        <Workout workoutActivityType="HKWorkoutActivityTypeRunning"
                 duration="30"
                 durationUnit="min">
            <WorkoutStatistics type="HKQuantityTypeIdentifierHeartRate"
                             startDate="2019-01-12 17:10:44 -0800"
                             endDate="2019-01-12 17:40:44 -0800"
                             minimum="120"
                             maximum="180"
                             average="150"
                             sum="4500"
                             unit="count/min"/>
        </Workout>
        '''
        element = ET.fromstring(xml)

        workout = parser.parse(element)

        assert 'statistics' in workout
        assert len(workout['statistics']) == 1
        assert workout['statistics'][0]['type'] == 'HKQuantityTypeIdentifierHeartRate'
        assert workout['statistics'][0]['minimum'] == '120'
        assert workout['statistics'][0]['maximum'] == '180'
        assert workout['statistics'][0]['average'] == '150'

    def test_parse_workout_with_events(self):
        """Test parsing workout with events."""
        parser = WorkoutParser()
        xml = '''
        <Workout workoutActivityType="HKWorkoutActivityTypeRunning"
                 duration="30"
                 durationUnit="min">
            <WorkoutEvent type="HKWorkoutEventTypePause"
                         date="2019-01-12 17:20:00 -0800"
                         duration="2"
                         durationUnit="min"/>
        </Workout>
        '''
        element = ET.fromstring(xml)

        workout = parser.parse(element)

        assert 'events' in workout
        assert len(workout['events']) == 1
        assert workout['events'][0]['type'] == 'HKWorkoutEventTypePause'
        assert workout['events'][0]['duration'] == '2'

    def test_to_snake_case(self):
        """Test camelCase to snake_case conversion."""
        parser = WorkoutParser()

        assert parser.to_snake_case('workoutActivityType') == 'workout_activity_type'
        assert parser.to_snake_case('totalDistance') == 'total_distance'
        assert parser.to_snake_case('duration') == 'duration'


class TestActivitySummaryParser:
    """Test ActivitySummaryParser functionality."""

    def test_parse_basic_activity(self, sample_activity_xml):
        """Test parsing a basic activity summary."""
        parser = ActivitySummaryParser()
        element = ET.fromstring(sample_activity_xml)

        activity = parser.parse(element)

        assert activity['date_components'] == '2019-01-12'
        assert activity['active_energy_burned'] == '542.5'
        assert activity['active_energy_burned_goal'] == '600'
        assert activity['active_energy_burned_unit'] == 'kcal'
        assert activity['apple_exercise_time'] == '45'
        assert activity['apple_exercise_time_goal'] == '30'
        assert activity['apple_stand_hours'] == '12'
        assert activity['apple_stand_hours_goal'] == '12'

    def test_activity_counter_increments(self, sample_activity_xml):
        """Test that parser counts activities."""
        parser = ActivitySummaryParser()
        assert parser.activities_parsed == 0

        element = ET.fromstring(sample_activity_xml)
        parser.parse(element)
        assert parser.activities_parsed == 1

        parser.parse(element)
        assert parser.activities_parsed == 2

    def test_date_components_to_date(self, sample_activity_xml):
        """Test date components are converted to date field."""
        parser = ActivitySummaryParser()
        element = ET.fromstring(sample_activity_xml)

        activity = parser.parse(element)

        assert 'date' in activity
        assert activity['date'] == '2019-01-12'

    def test_to_snake_case(self):
        """Test camelCase to snake_case conversion."""
        parser = ActivitySummaryParser()

        assert parser.to_snake_case('dateComponents') == 'date_components'
        assert parser.to_snake_case('activeEnergyBurned') == 'active_energy_burned'
        assert parser.to_snake_case('appleExerciseTime') == 'apple_exercise_time'

    def test_parse_activity_with_missing_fields(self):
        """Test parsing activity with missing optional fields."""
        xml = '<ActivitySummary dateComponents="2019-01-12"/>'
        parser = ActivitySummaryParser()
        element = ET.fromstring(xml)

        activity = parser.parse(element)

        assert activity['date_components'] == '2019-01-12'
        assert activity.get('active_energy_burned') == ''
        assert activity.get('apple_exercise_time') == ''
