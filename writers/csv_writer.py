"""CSV writer with batching support."""

import csv
import os
from collections import defaultdict
from config import Config


class CSVWriter:
    """Write health records to CSV files with batching."""

    def __init__(self, output_dir, batch_size=None):
        """Initialize CSV writer.

        Args:
            output_dir: Base output directory
            batch_size: Number of records to batch before writing
        """
        self.output_dir = output_dir
        self.batch_size = batch_size or Config.BATCH_SIZE
        self.batches = defaultdict(list)  # type_name -> list of records
        self.file_handles = {}  # type_name -> file handle
        self.csv_writers = {}  # type_name -> csv.DictWriter
        self.headers_written = set()  # Track which files have headers
        self.record_counts = defaultdict(int)  # Track records per type

    def add_record(self, type_name, record):
        """Add a record to the batch.

        Args:
            type_name: Normalized type name (used for filename)
            record: Record dictionary
        """
        self.batches[type_name].append(record)

        # Flush if batch is full
        if len(self.batches[type_name]) >= self.batch_size:
            self.flush_batch(type_name)

    def flush_batch(self, type_name):
        """Flush a batch of records to CSV.

        Args:
            type_name: Type name to flush
        """
        if not self.batches[type_name]:
            return

        records = self.batches[type_name]

        # Ensure output directory exists
        os.makedirs(self.output_dir, exist_ok=True)

        # Get or create CSV writer
        if type_name not in self.csv_writers:
            self._create_writer(type_name, records[0])

        # Write records
        writer = self.csv_writers[type_name]
        for record in records:
            # Flatten metadata if present
            flattened = self._flatten_record(record)
            writer.writerow(flattened)

        # Update counters
        self.record_counts[type_name] += len(records)

        # Clear batch
        self.batches[type_name] = []

    def flush_all(self):
        """Flush all pending batches."""
        for type_name in list(self.batches.keys()):
            self.flush_batch(type_name)

    def _create_writer(self, type_name, sample_record):
        """Create a CSV writer for a type.

        Args:
            type_name: Type name
            sample_record: Sample record to determine fields
        """
        filepath = os.path.join(self.output_dir, f"{type_name}.csv")

        # Determine if we're appending or creating new file
        file_exists = os.path.exists(filepath)
        mode = 'a' if file_exists else 'w'

        # Open file
        file_handle = open(filepath, mode, newline='', encoding=Config.CSV_ENCODING)
        self.file_handles[type_name] = file_handle

        # Get field names from sample record
        fieldnames = self._get_fieldnames(sample_record)

        # Create writer
        writer = csv.DictWriter(
            file_handle,
            fieldnames=fieldnames,
            delimiter=Config.CSV_DELIMITER,
            extrasaction='ignore',  # Ignore extra fields
        )

        # Write header if new file
        if not file_exists:
            writer.writeheader()
            self.headers_written.add(type_name)

        self.csv_writers[type_name] = writer

    def _get_fieldnames(self, record):
        """Get CSV field names from a record.

        Args:
            record: Record dictionary

        Returns:
            list: Field names in desired order
        """
        # Standard fields in desired order
        standard_fields = [
            'type',
            'source_name',
            'unit',
            'value',
            'creation_date',
            'start_date',
            'end_date',
            'device',
            'source_version',
        ]

        # Add any additional fields from record
        additional_fields = [
            key for key in record.keys()
            if key not in standard_fields and key != 'metadata'
        ]

        return [f for f in standard_fields if f in record] + additional_fields

    def _flatten_record(self, record):
        """Flatten a record for CSV output.

        Args:
            record: Record dictionary

        Returns:
            dict: Flattened record
        """
        flattened = record.copy()

        # Remove metadata (could be expanded to include key metadata fields)
        if 'metadata' in flattened:
            del flattened['metadata']

        return flattened

    def close(self):
        """Close all file handles."""
        # Flush any remaining batches
        self.flush_all()

        # Close all files
        for file_handle in self.file_handles.values():
            file_handle.close()

        self.file_handles.clear()
        self.csv_writers.clear()

    def get_stats(self):
        """Get statistics about records written.

        Returns:
            dict: Record counts by type
        """
        return dict(self.record_counts)

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
