"""Parser for Apple Health Record elements."""

from dateutil import parser as date_parser
from datetime import datetime
from typing import Dict, Any, List
from xml.etree.ElementTree import Element


class RecordParser:
    """Parse and normalize Record elements from Apple Health export."""

    # Fields to extract from Record elements
    RECORD_FIELDS: List[str] = [
        'type',
        'sourceName',
        'sourceVersion',
        'unit',
        'creationDate',
        'startDate',
        'endDate',
        'value',
        'device',
    ]

    # Additional metadata fields
    METADATA_FIELDS: List[str] = [
        'HKMetadataKeyHeartRateMotionContext',
        'HKMetadataKeyVO2MaxTestType',
    ]

    def __init__(self) -> None:
        """Initialize record parser."""
        self.records_parsed: int = 0

    def parse(self, element: Element) -> Dict[str, Any]:
        """Parse a Record element into a normalized dict.

        Args:
            element: XML element representing a Record

        Returns:
            dict: Normalized record data
        """
        record = {}

        # Extract standard attributes
        for field in self.RECORD_FIELDS:
            value = element.get(field, '')
            record[self.to_snake_case(field)] = value

        # Parse dates
        for date_field in ['creation_date', 'start_date', 'end_date']:
            if record.get(date_field):
                try:
                    record[date_field] = self.parse_date(record[date_field])
                except Exception:
                    pass  # Keep original string if parsing fails

        # Extract metadata if present
        metadata_elements = element.findall('MetadataEntry')
        if metadata_elements:
            metadata: Dict[str, str] = {}
            for meta_elem in metadata_elements:
                key = meta_elem.get('key', '')
                value = meta_elem.get('value', '')
                metadata[key] = value
            record['metadata'] = metadata

        self.records_parsed += 1
        return record

    @staticmethod
    def parse_date(date_string: str) -> str:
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
    def to_snake_case(camel_case: str) -> str:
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

    def get_record_type(self, element: Element) -> str:
        """Extract the record type from an element.

        Args:
            element: XML element

        Returns:
            str: Record type
        """
        return element.get('type', 'unknown')

    def normalize_type_name(self, type_name: str) -> str:
        """Normalize type name for use as filename.

        Args:
            type_name: Full Apple Health type name

        Returns:
            str: Normalized name suitable for filename
        """
        # Remove HKQuantityTypeIdentifier prefix
        if type_name.startswith('HKQuantityTypeIdentifier'):
            type_name = type_name[24:]
        elif type_name.startswith('HKCategoryTypeIdentifier'):
            type_name = type_name[24:]

        # Convert to snake_case
        return self.to_snake_case(type_name)
