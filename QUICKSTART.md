/# Quick Start Guide

## Installation

```bash
cd apple_health_converter
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Basic Usage

```bash
# Make sure you're in the virtual environment
source venv/bin/activate

# Run the converter (from parent directory)
python apple_health_converter/main.py Export.xml

# Or specify custom output directory
python apple_health_converter/main.py Export.xml --output my_data
```

## What You'll Get

After conversion completes, you'll have:

```
converted_data/
├── raw/
│   └── csv/
│       └── records/
│           ├── heart_rate.csv          # ~763K records
│           ├── active_energy_burned.csv # ~1.7M records
│           ├── step_count.csv          # ~380K records
│           ├── sleep_analysis.csv      # ~53K records
│           └── ... (one file per metric type)
└── metadata/
    └── conversion_summary.json         # Statistics and info
```

## Analyzing the Data

### Python

```python
import pandas as pd

# Load heart rate data
hr = pd.read_csv('converted_data/raw/csv/records/heart_rate.csv')

# Convert dates
hr['start_date'] = pd.to_datetime(hr['start_date'])

# Basic statistics
print(hr['value'].describe())

# Filter by date range
hr_2024 = hr[hr['start_date'].dt.year == 2024]

# Average heart rate by source
hr.groupby('source_name')['value'].mean()
```

### R

```r
library(readr)
library(dplyr)

# Load heart rate data
hr <- read_csv('converted_data/raw/csv/records/heart_rate.csv')

# Basic statistics
summary(hr$value)

# Average by source
hr %>%
  group_by(source_name) %>%
  summarise(avg_hr = mean(as.numeric(value), na.rm = TRUE))
```

## Performance

- **File Size**: 2.2 GB XML → ~500-800 MB of CSV files
- **Processing Time**: ~10-15 minutes for 5M+ records
- **Memory Usage**: Peak ~120-150 MB
- **Processing Speed**: ~10,000-30,000 records/second

## Common Tasks

### Find Available Metrics

```bash
# List all generated CSV files
ls -lh converted_data/raw/csv/records/

# Count records in each file
wc -l converted_data/raw/csv/records/*.csv
```

### Check Conversion Summary

```bash
# View conversion statistics
cat converted_data/metadata/conversion_summary.json | python -m json.tool
```

### Load Multiple Metrics

```python
import pandas as pd
import glob

# Load all CSV files
csv_files = glob.glob('converted_data/raw/csv/records/*.csv')
data = {
    file.split('/')[-1].replace('.csv', ''): pd.read_csv(file)
    for file in csv_files
}

# Access specific metric
steps = data['step_count']
heart_rate = data['heart_rate']
```

## Troubleshooting

**Out of memory errors:**
- Reduce `BATCH_SIZE` in `config.py` from 50000 to 25000

**Slow processing:**
- Ensure you're using an SSD
- Close other applications
- Check disk space (need ~1-2 GB free)

**Missing data:**
- Check `conversion_summary.json` for record counts
- Verify all records were exported from Health app

## Next Steps

- Phase 2: Workouts and Activity Summary support (coming soon)
- Phase 3: Daily/weekly/monthly aggregations
- Phase 4: JSON output format

## Support

For issues or questions, check the main README.md or create an issue.
