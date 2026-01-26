#!/usr/bin/env python3
"""List all available health metrics from converted data."""

import os
from pathlib import Path
import json


def main():
    """List all converted metrics with record counts."""

    records_dir = Path('converted_data/raw/csv/records')
    summary_path = Path('converted_data/metadata/conversion_summary.json')

    if not records_dir.exists():
        print("Error: converted_data directory not found.")
        print("Please run the converter first:")
        print("  python apple_health_converter/main.py Export.xml")
        return

    print("=== Available Health Metrics ===\n")

    # Get all CSV files
    csv_files = sorted(records_dir.glob('*.csv'))

    if not csv_files:
        print("No CSV files found.")
        return

    # Count lines in each file (approximate record count)
    metrics = []
    for csv_file in csv_files:
        metric_name = csv_file.stem.replace('_', ' ').title()

        # Count lines (subtract 1 for header)
        with open(csv_file) as f:
            record_count = sum(1 for _ in f) - 1

        file_size_mb = csv_file.stat().st_size / (1024 * 1024)

        metrics.append({
            'name': metric_name,
            'filename': csv_file.name,
            'records': record_count,
            'size_mb': file_size_mb
        })

    # Sort by record count descending
    metrics.sort(key=lambda x: x['records'], reverse=True)

    # Print table
    print(f"{'Metric':<40} {'Records':>12} {'Size':>10}")
    print("-" * 65)

    total_records = 0
    total_size = 0

    for metric in metrics:
        print(f"{metric['name']:<40} {metric['records']:>12,} {metric['size_mb']:>9.2f}M")
        total_records += metric['records']
        total_size += metric['size_mb']

    print("-" * 65)
    print(f"{'TOTAL':<40} {total_records:>12,} {total_size:>9.2f}M")

    # Show conversion summary if available
    if summary_path.exists():
        with open(summary_path) as f:
            summary = json.load(f)

        print(f"\n=== Conversion Info ===")
        print(f"Converted: {summary['conversion_date']}")
        print(f"Processing time: {summary['statistics']['processing_time']:.1f} seconds")
        print(f"Total records processed: {summary['statistics']['total_records']:,}")


if __name__ == '__main__':
    main()
