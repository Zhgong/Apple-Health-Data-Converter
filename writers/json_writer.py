"""JSON writer with batching support."""

import json
import os
from collections import defaultdict


class JSONWriter:
    """Manages JSON file writing with batching for multiple metric types."""

    def __init__(self, output_dir, batch_size=50000):
        self.output_dir = output_dir
        self.batch_size = batch_size
        self.buffers = defaultdict(list)  # type -> list of records

    def write_record(self, record_type, record_dict):
        """Write a single record, buffering until batch_size is reached."""
        self.buffers[record_type].append(record_dict)

        if len(self.buffers[record_type]) >= self.batch_size:
            self.flush(record_type)

    def flush(self, record_type=None):
        """Flush buffered records to disk."""
        if record_type:
            types_to_flush = [record_type]
        else:
            types_to_flush = list(self.buffers.keys())

        for rtype in types_to_flush:
            if not self.buffers[rtype]:
                continue

            filepath = os.path.join(self.output_dir, f"{rtype}.json")

            # Read existing data if file exists
            existing_data = []
            if os.path.exists(filepath):
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        existing_data = json.load(f)
                except (json.JSONDecodeError, FileNotFoundError):
                    existing_data = []

            # Append new data
            existing_data.extend(self.buffers[rtype])

            # Write back to file
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(existing_data, f, indent=2, default=str)

            self.buffers[rtype].clear()

    def close(self):
        """Flush all buffers."""
        for rtype in list(self.buffers.keys()):
            self.flush(rtype)
        self.buffers.clear()
