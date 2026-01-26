"""Configuration settings for Apple Health data converter."""

import os

class Config:
    """Central configuration for the converter."""

    # Input/Output settings
    INPUT_XML = 'export.xml'
    OUTPUT_DIR = 'converted_data'

    # Output formats
    FORMATS = ['csv', 'json']

    # Aggregation levels
    AGGREGATION_LEVELS = ['daily', 'weekly', 'monthly']

    # Processing settings
    BATCH_SIZE = 50000  # Records per batch for writing
    AGGREGATION_FLUSH_SIZE = 10000  # Flush aggregates every N records

    # Feature flags
    INCLUDE_RAW = True
    INCLUDE_AGGREGATED = True

    # Output directories
    RAW_DIR = os.path.join(OUTPUT_DIR, 'raw')
    AGGREGATED_DIR = os.path.join(OUTPUT_DIR, 'aggregated')
    METADATA_DIR = os.path.join(OUTPUT_DIR, 'metadata')

    # CSV settings
    CSV_DELIMITER = ','
    CSV_ENCODING = 'utf-8'

    # Memory management
    MAX_MEMORY_MB = 500

    # Logging
    LOG_LEVEL = 'INFO'
    LOG_FILE = os.path.join(METADATA_DIR, 'conversion_log.txt')

    @classmethod
    def create_output_structure(cls):
        """Create the output directory structure."""
        dirs = [
            cls.OUTPUT_DIR,
            cls.RAW_DIR,
            cls.AGGREGATED_DIR,
            cls.METADATA_DIR,
            os.path.join(cls.RAW_DIR, 'csv', 'records'),
            os.path.join(cls.RAW_DIR, 'json', 'records'),
        ]

        for level in cls.AGGREGATION_LEVELS:
            dirs.extend([
                os.path.join(cls.AGGREGATED_DIR, level, 'csv'),
                os.path.join(cls.AGGREGATED_DIR, level, 'json'),
            ])

        for dir_path in dirs:
            os.makedirs(dir_path, exist_ok=True)

        return dirs
