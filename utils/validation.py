"""Data validation utilities."""

from datetime import datetime


def validate_record(record):
    """Validate a health record."""
    required_fields = ['type', 'value', 'startDate']

    for field in required_fields:
        if field not in record:
            return False, f"Missing required field: {field}"

    return True, None


def validate_date_format(date_str):
    """Validate date string format."""
    try:
        datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        return True
    except (ValueError, AttributeError):
        return False


def sanitize_filename(name):
    """Sanitize a string for use as a filename."""
    # Remove HKQuantityTypeIdentifier or HKCategoryTypeIdentifier prefix
    if name.startswith('HKQuantityTypeIdentifier'):
        name = name[len('HKQuantityTypeIdentifier'):]
    elif name.startswith('HKCategoryTypeIdentifier'):
        name = name[len('HKCategoryTypeIdentifier'):]

    # Convert to snake_case
    result = []
    for i, char in enumerate(name):
        if char.isupper() and i > 0:
            result.append('_')
        result.append(char.lower())

    return ''.join(result)
