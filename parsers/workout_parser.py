"""Parser for Apple Health Workout elements."""

from dateutil import parser as date_parser


class WorkoutParser:
    """Parse and normalize Workout elements from Apple Health export."""

    # Fields to extract from Workout elements
    WORKOUT_FIELDS = [
        'workoutActivityType',
        'duration',
        'durationUnit',
        'totalDistance',
        'totalDistanceUnit',
        'totalEnergyBurned',
        'totalEnergyBurnedUnit',
        'sourceName',
        'sourceVersion',
        'device',
        'creationDate',
        'startDate',
        'endDate',
    ]

    def __init__(self):
        """Initialize workout parser."""
        self.workouts_parsed = 0

    def parse(self, element):
        """Parse a Workout element into a normalized dict.

        Args:
            element: XML element representing a Workout

        Returns:
            dict: Normalized workout data
        """
        workout = {}

        # Extract standard attributes
        for field in self.WORKOUT_FIELDS:
            value = element.get(field, '')
            workout[self.to_snake_case(field)] = value

        # Parse dates
        for date_field in ['creation_date', 'start_date', 'end_date']:
            if workout.get(date_field):
                try:
                    workout[date_field] = self.parse_date(workout[date_field])
                except Exception:
                    pass

        # Parse workout statistics (nested elements)
        workout_stats = []
        for stat_elem in element.findall('WorkoutStatistics'):
            stat = {
                'type': stat_elem.get('type', ''),
                'startDate': stat_elem.get('startDate', ''),
                'endDate': stat_elem.get('endDate', ''),
                'minimum': stat_elem.get('minimum', ''),
                'maximum': stat_elem.get('maximum', ''),
                'average': stat_elem.get('average', ''),
                'sum': stat_elem.get('sum', ''),
                'unit': stat_elem.get('unit', ''),
            }
            workout_stats.append(stat)

        if workout_stats:
            workout['statistics'] = workout_stats

        # Parse workout events (if any)
        workout_events = []
        for event_elem in element.findall('WorkoutEvent'):
            event = {
                'type': event_elem.get('type', ''),
                'date': event_elem.get('date', ''),
                'duration': event_elem.get('duration', ''),
                'durationUnit': event_elem.get('durationUnit', ''),
            }
            workout_events.append(event)

        if workout_events:
            workout['events'] = workout_events

        # Extract metadata if present
        metadata_elements = element.findall('MetadataEntry')
        if metadata_elements:
            metadata = {}
            for meta_elem in metadata_elements:
                key = meta_elem.get('key', '')
                value = meta_elem.get('value', '')
                metadata[key] = value
            workout['metadata'] = metadata

        self.workouts_parsed += 1
        return workout

    @staticmethod
    def parse_date(date_string):
        """Parse date string to ISO format.

        Args:
            date_string: Date string from XML

        Returns:
            str: ISO formatted date string
        """
        try:
            dt = date_parser.parse(date_string)
            return dt.isoformat()
        except Exception:
            return date_string

    @staticmethod
    def to_snake_case(camel_case):
        """Convert camelCase to snake_case.

        Args:
            camel_case: String in camelCase

        Returns:
            str: String in snake_case
        """
        result = []
        for i, char in enumerate(camel_case):
            if char.isupper() and i > 0:
                result.append('_')
            result.append(char.lower())
        return ''.join(result)

    def get_workout_type(self, element):
        """Extract the workout type from an element.

        Args:
            element: XML element

        Returns:
            str: Workout type
        """
        return element.get('workoutActivityType', 'unknown')

    def normalize_type_name(self, type_name):
        """Normalize workout type name for use as identifier.

        Args:
            type_name: Full Apple Health workout type name

        Returns:
            str: Normalized name
        """
        # Remove HKWorkoutActivityType prefix
        if type_name.startswith('HKWorkoutActivityType'):
            type_name = type_name[21:]

        # Convert to snake_case
        return self.to_snake_case(type_name)
