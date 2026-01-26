"""Conversion summary report writer."""

import json
import os
from datetime import datetime


class SummaryWriter:
    """Generates conversion summary reports."""

    def __init__(self, output_dir):
        self.output_dir = output_dir
        self.stats = {
            'conversion_date': datetime.now().isoformat(),
            'total_records': 0,
            'total_workouts': 0,
            'total_activity_summaries': 0,
            'record_types': {},
            'date_range': {
                'earliest': None,
                'latest': None
            },
            'processing_time': 0,
            'files_created': []
        }

    def increment_record_type(self, record_type, count=1):
        """Increment count for a record type."""
        if record_type not in self.stats['record_types']:
            self.stats['record_types'][record_type] = 0
        self.stats['record_types'][record_type] += count
        self.stats['total_records'] += count

    def update_date_range(self, date):
        """Update the date range with a new date."""
        if date is None:
            return

        date_str = date.isoformat() if hasattr(date, 'isoformat') else str(date)

        if self.stats['date_range']['earliest'] is None:
            self.stats['date_range']['earliest'] = date_str
        else:
            self.stats['date_range']['earliest'] = min(
                self.stats['date_range']['earliest'], date_str
            )

        if self.stats['date_range']['latest'] is None:
            self.stats['date_range']['latest'] = date_str
        else:
            self.stats['date_range']['latest'] = max(
                self.stats['date_range']['latest'], date_str
            )

    def set_processing_time(self, seconds):
        """Set the total processing time."""
        self.stats['processing_time'] = seconds

    def add_file(self, filepath):
        """Add a created file to the list."""
        self.stats['files_created'].append(filepath)

    def write_summary(self):
        """Write the summary to JSON and text files."""
        # Sort record types by count
        sorted_types = sorted(
            self.stats['record_types'].items(),
            key=lambda x: x[1],
            reverse=True
        )

        # Write JSON summary
        json_path = os.path.join(self.output_dir, 'conversion_summary.json')
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(self.stats, f, indent=2, default=str)

        # Write text summary
        txt_path = os.path.join(self.output_dir, 'conversion_summary.txt')
        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write("Apple Health Data Conversion Summary\n")
            f.write("=" * 50 + "\n\n")
            f.write(f"Conversion Date: {self.stats['conversion_date']}\n")
            f.write(f"Processing Time: {self.stats['processing_time']:.2f} seconds\n\n")

            f.write("Record Counts:\n")
            f.write("-" * 50 + "\n")
            f.write(f"Total Records: {self.stats['total_records']:,}\n")
            f.write(f"Total Workouts: {self.stats['total_workouts']:,}\n")
            f.write(f"Total Activity Summaries: {self.stats['total_activity_summaries']:,}\n\n")

            f.write("Top Record Types:\n")
            f.write("-" * 50 + "\n")
            for record_type, count in sorted_types[:20]:
                f.write(f"{record_type}: {count:,}\n")

            if self.stats['date_range']['earliest']:
                f.write(f"\nDate Range:\n")
                f.write("-" * 50 + "\n")
                f.write(f"Earliest: {self.stats['date_range']['earliest']}\n")
                f.write(f"Latest: {self.stats['date_range']['latest']}\n")

        return json_path, txt_path
