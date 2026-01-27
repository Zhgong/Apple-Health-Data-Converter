"""Data validation utilities."""

from datetime import datetime
from typing import Dict, Any, Tuple, Optional


def validate_record(record: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
    """Validate a health record.

    Args:
        record: Dictionary containing health record data

    Returns:
        Tuple of (is_valid, error_message)
    """
    required_fields = ['type', 'value', 'startDate']

    for field in required_fields:
        if field not in record:
            return False, f"Missing required field: {field}"

    return True, None


def validate_date_format(date_str: str) -> bool:
    """Validate date string format.

    Args:
        date_str: Date string to validate

    Returns:
        True if valid ISO format date, False otherwise
    """
    try:
        datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        return True
    except (ValueError, AttributeError):
        return False


def sanitize_filename(name: str) -> str:
    """Sanitize a string for use as a filename.

    Args:
        name: String to sanitize (e.g., 'HKQuantityTypeIdentifierHeartRate')

    Returns:
        Sanitized filename string (e.g., 'heart_rate')
    """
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
