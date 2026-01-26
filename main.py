#!/usr/bin/env python3
"""Main entry point for Apple Health data converter."""

import sys
import os
import argparse
import time
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import Config
from parsers.xml_parser import StreamingXMLParser
from parsers.record_parser import RecordParser
from parsers.workout_parser import WorkoutParser
from parsers.activity_parser import ActivitySummaryParser
from writers.csv_writer import CSVWriter
from utils.progress_tracker import ProgressTracker


class HealthDataConverter:
    """Main converter orchestrating the conversion process."""

    def __init__(self, input_file, output_dir=None):
        """Initialize converter.

        Args:
            input_file: Path to export.xml
            output_dir: Output directory (defaults to Config.OUTPUT_DIR)
        """
        self.input_file = input_file
        self.output_dir = output_dir or Config.OUTPUT_DIR
        self.start_time = None
        self.end_time = None
        self.stats = {}

    def convert(self):
        """Execute the conversion process."""
        print("=== Apple Health Data Converter ===\n")

        # Validate input file
        if not os.path.exists(self.input_file):
            print(f"Error: Input file not found: {self.input_file}")
            return False

        file_size_mb = os.path.getsize(self.input_file) / (1024 * 1024)
        print(f"Input file: {self.input_file}")
        print(f"File size: {file_size_mb:.2f} MB")
        print(f"Output directory: {self.output_dir}\n")

        # Create output directory structure
        print("Creating output directory structure...")
        Config.OUTPUT_DIR = self.output_dir
        Config.RAW_DIR = os.path.join(self.output_dir, 'raw')
        Config.METADATA_DIR = os.path.join(self.output_dir, 'metadata')
        Config.create_output_structure()

        # Initialize components
        print("Initializing parsers and writers...\n")
        xml_parser = StreamingXMLParser(self.input_file)
        record_parser = RecordParser()
        workout_parser = WorkoutParser()
        activity_parser = ActivitySummaryParser()

        # Create CSV writers
        records_output_dir = os.path.join(self.output_dir, 'raw', 'csv', 'records')
        csv_writer = CSVWriter(records_output_dir)

        workouts_output_dir = os.path.join(self.output_dir, 'raw', 'csv')
        workouts_writer = CSVWriter(workouts_output_dir)

        activities_output_dir = os.path.join(self.output_dir, 'raw', 'csv')
        activities_writer = CSVWriter(activities_output_dir)

        # Setup progress tracking
        progress = ProgressTracker(
            total_size_bytes=xml_parser.file_size,
            description="Processing health data"
        )
        progress.start()

        # Track last update time for progress
        last_update = time.time()
        last_bytes = 0

        # Define callback for record processing
        def process_record(element):
            """Process a single record element."""
            try:
                # Parse record
                record = record_parser.parse(element)

                # Get normalized type name
                type_name = record_parser.normalize_type_name(record.get('type', 'unknown'))

                # Write to CSV
                csv_writer.add_record(type_name, record)

                # Update progress periodically
                nonlocal last_update, last_bytes
                current_time = time.time()
                if current_time - last_update > 0.5:  # Update every 0.5 seconds
                    current_bytes, total_bytes, _ = xml_parser.get_progress()
                    bytes_delta = current_bytes - last_bytes

                    progress.update(bytes_delta)
                    progress.set_postfix(
                        records=f"{record_parser.records_parsed:,}",
                        mem=f"{progress.get_memory_mb():.0f}MB"
                    )

                    last_update = current_time
                    last_bytes = current_bytes

            except Exception as e:
                print(f"\nError processing record: {e}")

        # Define callback for workout processing
        def process_workout(element):
            """Process a single workout element."""
            try:
                # Parse workout
                workout = workout_parser.parse(element)

                # Write to CSV
                workouts_writer.add_record('workouts', workout)

            except Exception as e:
                print(f"\nError processing workout: {e}")

        # Define callback for activity summary processing
        def process_activity(element):
            """Process a single activity summary element."""
            try:
                # Parse activity summary
                activity = activity_parser.parse(element)

                # Write to CSV
                activities_writer.add_record('activity_summaries', activity)

            except Exception as e:
                print(f"\nError processing activity: {e}")

        # Start conversion
        print("Starting conversion...")
        self.start_time = datetime.now()

        try:
            # Parse XML with streaming parser
            parse_stats = xml_parser.parse(
                record_callback=process_record,
                workout_callback=process_workout,
                activity_callback=process_activity
            )

            # Ensure final progress update
            progress.update(xml_parser.file_size - last_bytes)

            # Close progress bar
            progress.close()

            # Flush remaining data
            print("\nFlushing remaining data...")
            csv_writer.close()
            workouts_writer.close()
            activities_writer.close()

            # Record end time
            self.end_time = datetime.now()

            # Collect statistics
            self.stats = {
                'parse_stats': parse_stats,
                'record_counts': csv_writer.get_stats(),
                'total_records': record_parser.records_parsed,
                'total_workouts': workout_parser.workouts_parsed,
                'total_activities': activity_parser.activities_parsed,
                'processing_time': (self.end_time - self.start_time).total_seconds(),
                'file_size_mb': file_size_mb,
            }

            # Print summary
            self._print_summary()

            # Write metadata
            self._write_metadata()

            print("\n✓ Conversion completed successfully!")
            return True

        except KeyboardInterrupt:
            print("\n\nConversion interrupted by user.")
            progress.close()
            csv_writer.close()
            workouts_writer.close()
            activities_writer.close()
            return False

        except Exception as e:
            print(f"\n\nError during conversion: {e}")
            import traceback
            traceback.print_exc()
            progress.close()
            csv_writer.close()
            workouts_writer.close()
            activities_writer.close()
            return False

    def _print_summary(self):
        """Print conversion summary."""
        print("\n" + "="*60)
        print("CONVERSION SUMMARY")
        print("="*60)

        print(f"\nProcessing time: {self.stats['processing_time']:.2f} seconds")
        print(f"Records processed: {self.stats['total_records']:,}")
        print(f"Workouts processed: {self.stats['total_workouts']:,}")
        print(f"Activity summaries processed: {self.stats['total_activities']:,}")
        print(f"Processing speed: {self.stats['total_records'] / self.stats['processing_time']:.0f} records/sec")

        print(f"\nRecords by type:")
        record_counts = self.stats['record_counts']
        # Sort by count descending
        sorted_types = sorted(record_counts.items(), key=lambda x: x[1], reverse=True)

        # Show top 20 types
        for type_name, count in sorted_types[:20]:
            print(f"  {type_name}: {count:,}")

        if len(sorted_types) > 20:
            remaining = sum(count for _, count in sorted_types[20:])
            print(f"  ... and {len(sorted_types) - 20} more types ({remaining:,} records)")

        print(f"\nOutput location: {self.output_dir}")
        print("="*60)

    def _write_metadata(self):
        """Write conversion metadata to file."""
        import json

        metadata = {
            'conversion_date': datetime.now().isoformat(),
            'input_file': self.input_file,
            'output_directory': self.output_dir,
            'statistics': self.stats,
        }

        metadata_file = os.path.join(self.output_dir, 'metadata', 'conversion_summary.json')
        with open(metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2)

        print(f"\nMetadata written to: {metadata_file}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Convert Apple Health export.xml to organized CSV and JSON files'
    )
    parser.add_argument(
        'input',
        nargs='?',
        default='export.xml',
        help='Path to export.xml file (default: export.xml)'
    )
    parser.add_argument(
        '--output',
        '-o',
        default='converted_data',
        help='Output directory (default: converted_data)'
    )

    args = parser.parse_args()

    # Create converter and run
    converter = HealthDataConverter(args.input, args.output)
    success = converter.convert()

    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
