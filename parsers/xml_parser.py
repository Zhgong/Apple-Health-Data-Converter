"""Streaming XML parser for Apple Health export."""

import xml.etree.ElementTree as ET
import os
from collections import defaultdict


class StreamingXMLParser:
    """Memory-efficient streaming XML parser using iterparse."""

    def __init__(self, xml_file_path):
        """Initialize the streaming parser.

        Args:
            xml_file_path: Path to the export.xml file
        """
        self.xml_file_path = xml_file_path
        self.file_size = os.path.getsize(xml_file_path)
        self.bytes_processed = 0

    def parse(self, record_callback=None, workout_callback=None, activity_callback=None):
        """Stream parse the XML file and invoke callbacks for each element type.

        Args:
            record_callback: Function to call for each Record element
            workout_callback: Function to call for each Workout element
            activity_callback: Function to call for each ActivitySummary element

        Returns:
            dict: Statistics about parsed elements
        """
        stats = defaultdict(int)
        stats['total_bytes'] = self.file_size

        try:
            # Create iterparse iterator with only 'end' events
            context = ET.iterparse(
                self.xml_file_path,
                events=('end',)
            )

            # Track file position for progress
            last_position = 0
            root = None

            for event, elem in context:
                # Capture root element reference on first iteration
                if root is None:
                    root = elem

                # Update bytes processed (approximate based on element count)
                current_position = stats['total_elements'] * 400  # Rough estimate
                if current_position > last_position + 1000000:  # Update every ~1MB
                    self.bytes_processed = min(current_position, self.file_size)
                    last_position = current_position

                # Route to appropriate callback based on element tag
                if elem.tag == 'Record':
                    stats['records'] += 1
                    if record_callback:
                        record_callback(elem)

                elif elem.tag == 'Workout':
                    stats['workouts'] += 1
                    if workout_callback:
                        workout_callback(elem)

                elif elem.tag == 'ActivitySummary':
                    stats['activity_summaries'] += 1
                    if activity_callback:
                        activity_callback(elem)

                stats['total_elements'] += 1

                # Clear element to free memory (but keep the root)
                if elem.tag != 'HealthData':
                    elem.clear()

            # Clear root element at the end
            if root is not None:
                root.clear()

        except ET.ParseError as e:
            print(f"XML Parse Error: {e}")
            raise
        except Exception as e:
            print(f"Error parsing XML: {e}")
            raise

        return dict(stats)

    def get_progress(self):
        """Get current parsing progress.

        Returns:
            tuple: (bytes_processed, total_bytes, percentage)
        """
        percentage = (self.bytes_processed / self.file_size * 100) if self.file_size > 0 else 0
        return self.bytes_processed, self.file_size, percentage


class QuickXMLAnalyzer:
    """Quick analyzer to scan XML and gather statistics without full parsing."""

    def __init__(self, xml_file_path):
        """Initialize analyzer.

        Args:
            xml_file_path: Path to the export.xml file
        """
        self.xml_file_path = xml_file_path

    def analyze(self, max_records=1000):
        """Analyze XML structure and gather statistics.

        Args:
            max_records: Maximum number of records to scan

        Returns:
            dict: Analysis results
        """
        stats = {
            'record_types': defaultdict(int),
            'total_records': 0,
            'total_workouts': 0,
            'total_activities': 0,
            'sample_records': [],
        }

        try:
            context = ET.iterparse(self.xml_file_path, events=('end',))

            for event, elem in context:
                if elem.tag == 'Record':
                    stats['total_records'] += 1
                    record_type = elem.get('type', 'unknown')
                    stats['record_types'][record_type] += 1

                    # Collect sample records
                    if len(stats['sample_records']) < 10:
                        stats['sample_records'].append({
                            'type': record_type,
                            'unit': elem.get('unit', ''),
                            'value': elem.get('value', ''),
                        })

                elif elem.tag == 'Workout':
                    stats['total_workouts'] += 1

                elif elem.tag == 'ActivitySummary':
                    stats['total_activities'] += 1

                # Clear element
                elem.clear()

                # Stop after max_records
                if stats['total_records'] >= max_records:
                    break

        except Exception as e:
            print(f"Error analyzing XML: {e}")

        # Convert defaultdict to regular dict for JSON serialization
        stats['record_types'] = dict(stats['record_types'])

        return stats
