"""Parser for Apple Health ActivitySummary elements."""

from dateutil import parser as date_parser


class ActivitySummaryParser:
    """Parse and normalize ActivitySummary elements from Apple Health export."""

    # Fields to extract from ActivitySummary elements
    ACTIVITY_FIELDS = [
        'dateComponents',
        'activeEnergyBurned',
        'activeEnergyBurnedGoal',
        'activeEnergyBurnedUnit',
        'appleMoveTime',
        'appleMoveTimeGoal',
        'appleExerciseTime',
        'appleExerciseTimeGoal',
        'appleStandHours',
        'appleStandHoursGoal',
    ]

    def __init__(self):
        """Initialize activity summary parser."""
        self.activities_parsed = 0

    def parse(self, element):
        """Parse an ActivitySummary element into a normalized dict.

        Args:
            element: XML element representing an ActivitySummary

        Returns:
            dict: Normalized activity summary data
        """
        activity = {}

        # Extract standard attributes
        for field in self.ACTIVITY_FIELDS:
            value = element.get(field, '')
            activity[self.to_snake_case(field)] = value

        # Parse date components (format: "2019-01-12")
        if activity.get('date_components'):
            try:
                # Date components are in YYYY-MM-DD format
                activity['date'] = activity['date_components']
            except Exception:
                pass

        self.activities_parsed += 1
        return activity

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
