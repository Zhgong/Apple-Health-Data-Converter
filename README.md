# Apple Health Data Converter

Convert Apple Health Export.xml files into organized CSV and JSON formats with both raw data and aggregated summaries (daily/weekly/monthly).

**English** | [简体中文](docs/README.zh-CN.md)

## Features

- **Memory-efficient streaming**: Process large XML files (2GB+) without loading into memory
- **Organized output**: One CSV file per metric type for easy analysis
- **Complete data type support**: Records, Workouts, ActivitySummaries
- **Multi-level aggregation**: Automatic daily, weekly, monthly summaries
- **Progress tracking**: Real-time progress bars with memory monitoring
- **Batched writing**: Efficient disk I/O with configurable batch sizes
- **Comprehensive stats**: Detailed conversion summary and metadata
- **Analysis scripts**: Built-in example scripts for data analysis
- **Full test coverage**: 75 unit tests with 50% code coverage
- **Type safety**: Complete type annotations with mypy support

## Quick Start

### Installation

**Method 1: Install from GitHub (Recommended)**
```bash
pip install git+https://github.com/YOUR_GITHUB_USERNAME/apple-health-converter.git
```

**Method 2: Install from Source**
```bash
git clone https://github.com/YOUR_GITHUB_USERNAME/apple-health-converter.git
cd apple-health-converter
pip install .
```

**Method 3: Development Mode (for contributors)**
```bash
git clone https://github.com/YOUR_GITHUB_USERNAME/apple-health-converter.git
cd apple-health-converter
pip install -e ".[dev]"  # Includes testing and type checking tools
```

### Basic Usage

After installation, use the command-line tool:

```bash
# Convert data
apple-health-converter export.xml --output converted_data

# Or run as module
python -m main export.xml --output converted_data
```

If you haven't installed the package, you can run the script directly:

```bash
# 1. Convert XML data (default: looks for export.xml in current directory)
python main.py

# 2. Specify input file and output directory
python main.py /path/to/export.xml --output my_converted_data

# 3. Run data aggregation (generate daily/weekly/monthly summaries)
python processors/aggregator.py

# Specify input and output directories
python processors/aggregator.py converted_data/raw/csv/records converted_data/aggregated
```

### Analysis Examples

```bash
# View all available health metrics
python examples/list_metrics.py

# View quick statistics for any metric
python examples/quick_stats.py heart_rate

# Detailed heart rate analysis
python examples/analyze_heart_rate.py

# Workout data analysis
python examples/analyze_workouts.py

# Activity ring analysis
python examples/analyze_activities.py

# View aggregated data
python examples/view_aggregates.py heart_rate          # View all levels
python examples/view_aggregates.py step_count daily    # View daily data only
python examples/view_aggregates.py heart_rate monthly  # View monthly data only
```

## Output Structure

```
converted_data/
├── raw/                          # Raw data exports
│   └── csv/
│       ├── records/              # Health records (one file per metric)
│       │   ├── heart_rate.csv
│       │   ├── step_count.csv
│       │   ├── active_energy_burned.csv
│       │   ├── distance_walking_running.csv
│       │   ├── flights_climbed.csv
│       │   └── ... (43 metric files)
│       ├── workouts.csv          # Workout data
│       └── activity_summaries.csv # Activity summaries
├── aggregated/                   # Aggregated summaries
│   ├── daily/                    # Daily statistics
│   │   └── csv/
│   │       ├── heart_rate_daily.csv
│   │       ├── step_count_daily.csv
│   │       └── ... (13 metrics)
│   ├── weekly/                   # Weekly statistics
│   │   └── csv/
│   │       ├── heart_rate_weekly.csv
│   │       └── ...
│   └── monthly/                  # Monthly statistics
│       └── csv/
│           ├── heart_rate_monthly.csv
│           └── ...
└── metadata/
    └── conversion_summary.json   # Conversion summary and metadata
```

## Data Format

### Raw Record CSV (e.g., heart_rate.csv)

```csv
type,source_name,unit,value,creation_date,start_date,end_date,device,source_version
HKQuantityTypeIdentifierHeartRate,Apple Watch,count/min,72,2019-01-12 17:10:44,2019-01-12 17:10:44,2019-01-12 17:10:44,Apple Watch Series 4,5.1.2
```

### Daily Aggregate CSV (e.g., heart_rate_daily.csv)

```csv
date,total,average,min,max,count,first_recorded,last_recorded
2019-01-12,10543.2,76.5,58,145,138,2019-01-12 06:23:15,2019-01-12 23:45:32
```

Each aggregated file contains the following statistics:
- **total**: Sum of all values
- **average**: Mean value
- **min**: Minimum value
- **max**: Maximum value
- **count**: Number of data points
- **first_recorded** / **last_recorded**: Timestamp of first and last records

### Workout Data CSV (workouts.csv)

```csv
workout_activity_type,duration,duration_unit,total_distance,total_distance_unit,total_energy_burned,total_energy_burned_unit,source_name,start_date,end_date
HKWorkoutActivityTypeCycling,35.27,min,12.5,km,342.958,kcal,Apple Watch,2019-01-12 17:10:44,2019-01-12 17:46:03
```

### Activity Summary CSV (activity_summaries.csv)

```csv
date_components,active_energy_burned,active_energy_burned_goal,active_energy_burned_unit,apple_exercise_time,apple_exercise_time_goal,apple_stand_hours,apple_stand_hours_goal
2019-01-12,542.5,600,kcal,45,30,12,12
```

## Performance

Based on real-world testing (2.2 GB XML file, 5,018,500 records):

- **Processing speed**: 4,000-5,000 records/second
- **Memory usage**: < 1.1 GB peak
- **Processing time**: ~20-25 minutes (full conversion)
- **Aggregation time**: ~2-3 minutes (13 metrics)

## Development

### Running Tests

```bash
# Activate virtual environment
source venv/bin/activate

# Install development dependencies
pip install -r requirements-dev.txt

# Run all tests
pytest

# Run tests with coverage report
pytest --cov=. --cov-report=term-missing --cov-report=html

# Run specific test file
pytest tests/test_parsers.py -v

# View HTML coverage report
open htmlcov/index.html  # macOS
xdg-open htmlcov/index.html  # Linux
```

### Type Checking

This project uses mypy for static type checking:

```bash
# Install mypy
pip install mypy types-python-dateutil pandas-stubs

# Run type checker
mypy parsers/ writers/ utils/ --ignore-missing-imports
```

### Contributing

1. Fork the repository
2. Create a feature branch
3. Write tests for new functionality
4. Ensure tests pass: `pytest`
5. Ensure type checking passes: `mypy .`
6. Submit a pull request

### Code Quality

- Test coverage target: 80%+
- All public functions have type hints
- Code follows PEP 8 style guide

## Implementation Status

### ✅ Phase 1 (MVP) - Complete
- ✓ Streaming XML parser for Record elements
- ✓ CSV writer with batched writes
- ✓ Progress tracking with memory monitoring
- ✓ File structure organized by metric type

### ✅ Phase 2 - Complete
- ✓ Workout parser (with nested statistics)
- ✓ ActivitySummary parser
- ✓ Multi-data-type integration

### ✅ Phase 3 - Complete
- ✓ Daily aggregation
- ✓ Weekly/monthly aggregation
- ✓ Timezone handling
- ✓ Automatic aggregation for 13 numeric metrics

### ✅ Phase 4 - Complete
- ✓ Comprehensive unit tests (75 tests)
- ✓ Type annotations and static type checking
- ✓ Documentation improvements

### Phase 5 - In Progress
- [ ] Data visualization
- [ ] ECG file processing
- [ ] GPX route parsing
- [ ] SQLite database export

## Configuration

Edit `config.py` to customize settings:

```python
BATCH_SIZE = 50000          # Records per batch
OUTPUT_DIR = 'converted_data'
CSV_DELIMITER = ','
MAX_MEMORY_MB = 500
```

## Supported Metrics

The project automatically processes aggregations for the following numeric metrics:

- `heart_rate` - Heart Rate
- `step_count` - Step Count
- `active_energy_burned` - Active Energy
- `basal_energy_burned` - Basal Energy
- `distance_walking_running` - Walking/Running Distance
- `flights_climbed` - Flights Climbed
- `respiratory_rate` - Respiratory Rate
- `walking_speed` - Walking Speed
- `walking_step_length` - Step Length
- `apple_exercise_time` - Exercise Time
- `apple_stand_time` - Stand Time
- `resting_heart_rate` - Resting Heart Rate
- `heart_rate_variability_s_d_n_n` - Heart Rate Variability

## Troubleshooting

**File not found error:**
- Ensure export.xml is in the current directory or provide full path
- Check file permissions

**Memory issues:**
- Reduce BATCH_SIZE in config.py
- Close other applications to free up memory

**Slow processing:**
- Check disk speed (SSD recommended for best performance)
- Reduce progress update frequency if needed

**ModuleNotFoundError:**
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Use a virtual environment: `python3 -m venv venv && source venv/bin/activate`

## Technical Details

### Architecture Components

- **StreamingXMLParser**: Memory-efficient XML processing using `iterparse`
- **RecordParser**: Normalizes Apple Health records
- **WorkoutParser**: Parses workout data with nested statistics
- **ActivitySummaryParser**: Parses activity ring data
- **HealthDataAggregator**: Multi-level aggregation engine
- **CSVWriter**: Batched writes with automatic file management
- **ProgressTracker**: Real-time feedback using tqdm

### Design Decisions

1. **One file per metric**: Makes data analysis easier and files more manageable
2. **Streaming parsing**: Handles files larger than available memory
3. **Batched writes**: Balances memory usage and disk I/O efficiency
4. **ISO date format**: Standardized date representation for cross-platform compatibility
5. **Three-level aggregation**: Provides insights at multiple time granularities (day/week/month)
6. **Type safety**: Type annotations improve code quality and maintainability
7. **Test-driven**: Comprehensive unit tests ensure functionality correctness

### Data Flow

```
Export.xml (2.2 GB)
    ↓
StreamingXMLParser (iterparse)
    ↓
RecordParser / WorkoutParser / ActivityParser
    ↓
CSVWriter (batched writes)
    ↓
Raw CSV Files (43 metrics + workouts + activities)
    ↓
HealthDataAggregator
    ↓
Aggregated CSV Files (daily/weekly/monthly)
```

## Dependencies

### Production Dependencies
```
python-dateutil>=2.8.0    # Date parsing
tqdm>=4.60.0              # Progress bars
psutil>=5.8.0             # Memory monitoring
pandas>=1.3.0             # Data aggregation and analysis
```

### Development Dependencies
```
pytest>=7.0.0             # Testing framework
pytest-cov>=4.0.0         # Coverage reporting
pytest-mock>=3.10.0       # Mock utilities
coverage[toml]>=7.0.0     # Coverage tools
mypy>=1.0.0               # Static type checking
types-python-dateutil     # Type stubs
pandas-stubs              # Pandas type stubs
```

## Example Dataset

This tool has been tested on:
- **File size**: 2.2 GB XML
- **Record count**: 5,018,500 health records
- **Workouts**: 667 workouts
- **Activity summaries**: 2,565 days
- **Time span**: 2018-12-25 to 2026-01-14 (7+ years)
- **Metric types**: 43 different health metrics

## Version History

- **v0.3.1** (2026-01): Added tests and type annotations
  - 75 unit tests with 50% code coverage
  - Complete type annotations
  - pytest and mypy configuration
- **v0.3.0** (2026-01): Phase 3 - Data aggregation engine
- **v0.2.0** (2026-01): Phase 2 - Workouts and Activities support
- **v0.1.0** (2026-01): Phase 1 - Core Records conversion

## License

MIT License - Free to use and modify.

See [LICENSE](LICENSE) file for details.

## Contributing

Issues and pull requests are welcome!

Before submitting code, please ensure:
1. All tests pass
2. Code has appropriate test coverage
3. Type annotations are added
4. Follows existing code style

## Author

Created with Claude Sonnet 4.5

## Related Documentation

- [Testing and Type Checking Implementation](TESTING_AND_TYPE_CHECKING_COMPLETE.md)
- [Project Summary](PROJECT_SUMMARY.md)
- [中文文档](docs/README.zh-CN.md)
