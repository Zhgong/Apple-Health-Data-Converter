"""Pytest configuration and shared fixtures."""

import pytest
import tempfile
import os
from pathlib import Path


@pytest.fixture
def temp_dir():
    """Create a temporary directory for test outputs."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield tmpdir


@pytest.fixture
def sample_record_xml():
    """Sample health record XML element."""
    return '''
    <Record type="HKQuantityTypeIdentifierHeartRate"
            sourceName="Apple Watch"
            unit="count/min"
            value="72"
            creationDate="2019-01-12 17:10:44 -0800"
            startDate="2019-01-12 17:10:44 -0800"
            endDate="2019-01-12 17:10:44 -0800">
        <MetadataEntry key="HKMetadataKeyHeartRateMotionContext" value="0"/>
    </Record>
    '''


@pytest.fixture
def sample_workout_xml():
    """Sample workout XML element."""
    return '''
    <Workout workoutActivityType="HKWorkoutActivityTypeCycling"
             duration="35.27"
             durationUnit="min"
             totalDistance="12.5"
             totalDistanceUnit="km"
             totalEnergyBurned="342.958"
             totalEnergyBurnedUnit="kcal"
             sourceName="Apple Watch"
             creationDate="2019-01-12 17:10:44 -0800"
             startDate="2019-01-12 17:10:44 -0800"
             endDate="2019-01-12 17:46:03 -0800">
    </Workout>
    '''


@pytest.fixture
def sample_activity_xml():
    """Sample activity summary XML element."""
    return '''
    <ActivitySummary dateComponents="2019-01-12"
                     activeEnergyBurned="542.5"
                     activeEnergyBurnedGoal="600"
                     activeEnergyBurnedUnit="kcal"
                     appleExerciseTime="45"
                     appleExerciseTimeGoal="30"
                     appleStandHours="12"
                     appleStandHoursGoal="12">
    </ActivitySummary>
    '''
