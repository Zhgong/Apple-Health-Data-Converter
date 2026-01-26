"""Timezone handling utilities."""

from datetime import datetime
import re


def parse_date(date_str):
    """Parse various date formats from Apple Health export.

    Handles formats like:
    - 2019-01-12 17:10:44 -0800
    - 2019-01-12 17:10:44 +0000
    """
    if not date_str:
        return None

    # Try parsing with timezone offset
    try:
        # Replace timezone format from -0800 to -08:00 for ISO format
        if re.match(r'.*[+-]\d{4}$', date_str):
            date_str = date_str[:-2] + ':' + date_str[-2:]
        return datetime.fromisoformat(date_str)
    except ValueError:
        pass

    # Try without timezone
    try:
        return datetime.fromisoformat(date_str)
    except ValueError:
        pass

    return None


def format_date(dt, include_time=True):
    """Format datetime for output."""
    if dt is None:
        return ''

    if include_time:
        return dt.strftime('%Y-%m-%d %H:%M:%S')
    else:
        return dt.strftime('%Y-%m-%d')


def get_date_key(dt):
    """Get date key for aggregation (YYYY-MM-DD)."""
    if dt is None:
        return None
    return dt.strftime('%Y-%m-%d')
