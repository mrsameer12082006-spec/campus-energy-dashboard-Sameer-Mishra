# Energy Dashboard Pipeline - Capstone Project

## Project Overview
A comprehensive data pipeline for analyzing campus electricity usage, from raw meter data to actionable insights through visualization and reporting.

## Directory Structure
```
Capstone Project Python/
├── energy_dashboard.py          # Main pipeline script
├── data/                        # Input data directory
│   ├── building_admin.csv       # Admin building meter readings
│   ├── building_library.csv     # Library building meter readings
│   └── building_science.csv     # Science building meter readings
├── output/                      # Generated output files
│   ├── dashboard.png            # Multi-chart visualization
│   ├── cleaned_energy_data.csv  # Processed dataset
│   ├── building_summary.csv     # Statistics by building
│   └── summary.txt              # Executive summary report
└── energy_dashboard.log         # Execution log file
```

## Implementation Summary

### Task 1: Data Ingestion and Validation ✓
**File**: `energy_dashboard.py` → `DataIngestion` class

**Key Features**:
- Automatically discovers and reads all CSV files from `/data/` directory
- Validates required columns (`timestamp`, `kwh`)
- Handles corrupt data with `on_bad_lines='skip'`
- Adds metadata (building name extracted from filename)
- Logs all errors and warnings to file and console
- Combines multiple building files into single DataFrame (84 records total)

**Output**: `df_combined` with columns: `timestamp`, `kwh`, `building`

---

### Task 2: Core Aggregation Logic ✓
**File**: `energy_dashboard.py` → `AggregationLogic` class

**Implemented Functions**:

1. **`calculate_daily_totals()`**
   - Groups by date, sums daily consumption
   - Output: 7 days of data (Nov 1-7, 2024)

2. **`calculate_weekly_aggregates()`**
   - Uses ISO week numbering with `.dt.isocalendar()`
   - Output: Weekly totals across 2 weeks

3. **`building_wise_summary()`**
   - Aggregates by building using `.groupby()`
   - Returns: mean, min, max, total consumption + reading count
   - Results:
     - **Science**: 361.11 kWh avg, 10,111.20 kWh total (48.3%)
     - **Admin**: 234.94 kWh avg, 6,578.20 kWh total (31.4%)
     - **Library**: 151.03 kWh avg, 4,228.90 kWh total (20.2%)

---

### Task 3: Object-Oriented Modeling ✓
**File**: `energy_dashboard.py` → OOP Classes

**Class Hierarchy**:

```
MeterReading
├── timestamp: datetime
├── kwh: float
└── __repr__()

Building
├── name: str
├── meter_readings: List[MeterReading]
├── add_reading(timestamp, kwh)
├── calculate_total_consumption() → float
├── calculate_average_consumption() → float
├── get_peak_reading() → MeterReading
└── generate_report() → str

BuildingManager
├── buildings: Dict[str, Building]
├── add_building(building)
├── populate_from_dataframe(df)
├── get_all_reports() → str
└── get_summary() → Dict
```

**Features**:
- 3 Building objects created (admin, library, science)
- Each building contains 28 meter readings
- Methods for consumption analysis and report generation
- BuildingManager orchestrates all buildings

---

### Task 4: Visual Output with Matplotlib ✓
**File**: `energy_dashboard.py` → `DashboardVisualizer` class

**Generated Visualizations** (saved as `dashboard.png`):

1. **Trend Line** (Top-left)
   - Daily campus consumption over 7 days
   - Shows trend from ~2,872 kWh to ~3,050 kWh
   - Line plot with markers for clarity

2. **Bar Chart** (Top-right)
   - Average consumption by building (3 buildings)
   - Science building leads at 361 kWh average
   - Color-coded bars for easy comparison

3. **Scatter Plot** (Bottom-left)
   - Hourly consumption pattern by building
   - X-axis: Hour of day (0-23)
   - Y-axis: kWh consumption
   - Separate marker per building with legend

4. **Heatmap** (Bottom-right)
   - Hourly consumption intensity
   - Color intensity shows peak hours
   - Yellow-to-red gradient (YlOrRd colormap)

**Layout**: 2×2 subplot grid with unified title, 300 DPI, 16×12 inches

---

### Task 5: Persistence and Executive Summary ✓
**File**: `energy_dashboard.py` → `ReportGenerator` class

**Exported Files**:

#### 1. **cleaned_energy_data.csv**
- All 84 meter readings with timestamps
- Cleaned and sorted by timestamp
- Columns: `timestamp`, `kwh`, `building`

#### 2. **building_summary.csv**
- One row per building
- Columns: `total`, `average`, `peak`, `readings`
- Summary statistics ready for further analysis

#### 3. **summary.txt** (Executive Report)
Comprehensive text report including:

**Metrics Provided**:
- Total Campus Consumption: 20,918.30 kWh
- Total Meter Readings: 84
- Average Daily Consumption: 2,988.33 kWh
- Date Range: 2024-11-01 to 2024-11-07
- Highest Consuming Building: Science (48.3% of total)
- Peak Load: 505.20 kWh at 2024-11-06 18:00:00
- Peak Hour: 18:00 (6 PM) with 345.49 kWh average

**Building Breakdown**:
```
science    10,111.20 kWh (48.3%)
admin       6,578.20 kWh (31.4%)
library     4,228.90 kWh (20.2%)
```

**Actionable Recommendations**:
1. Focus energy conservation on science building
2. Investigate peak loads at 18:00 hours
3. Monitor daily trends for seasonal patterns
4. Implement load balancing strategies

---

## How to Run

### Prerequisites
```powershell
pip install pandas matplotlib
```

### Execution
```powershell
cd "path\to\Capstone Project Python"
python energy_dashboard.py
```

### Output
- **Console**: Real-time logging + executive summary
- **Files**: 4 output files (PNG, 3× CSV/TXT)
- **Log**: `energy_dashboard.log` for debugging

---

## Key Technologies Used

| Component | Technology |
|-----------|-----------|
| Data Processing | Pandas 2.x |
| Visualization | Matplotlib 3.x |
| OOP Design | Python 3.13 |
| Data Format | CSV (RFC 4180) |
| Logging | Python logging module |
| Date/Time | datetime, pandas.Timestamp |

---

## Learning Objectives Achieved

✅ **Data Ingestion**: Multi-file CSV reading with error handling
✅ **Data Validation**: Schema validation and data quality checks
✅ **Pandas Skills**: `.groupby()`, `.resample()`, time-series operations
✅ **OOP Design**: Classes, inheritance, composition patterns
✅ **Data Aggregation**: Time-series and categorical grouping
✅ **Visualization**: Multi-chart dashboards, subplots, formatting
✅ **Report Generation**: Templated text reports with metrics
✅ **Error Handling**: Try-except blocks, logging, data recovery
✅ **Automation**: End-to-end pipeline from raw data to insights

---

## Sample Data Insights

- **Time Period**: Nov 1-7, 2024 (7 days, 4 readings per building per day)
- **Total Energy**: 20.9 MWh across 3 buildings
- **Peak Period**: Evening hours (18:00) with 345 kWh average
- **Highest Load**: Science building at 505.2 kWh single reading
- **Growth Trend**: Consumption increases through week from 2,872 to 3,051 kWh/day

---

## Customization Guide

### Adding New Buildings
1. Add CSV file to `/data/` directory with format: `building_{name}.csv`
2. File must have `timestamp` and `kwh` columns
3. Re-run script—pipeline auto-detects new buildings

### Adjusting Time Periods
Edit aggregation in `AggregationLogic`:
- Daily: `.dt.date`
- Weekly: `.dt.isocalendar().week`
- Monthly: `.dt.to_period('M')`
- Hourly: `.dt.hour`

### Custom Visualizations
Extend `DashboardVisualizer` class with new methods:
```python
def _plot_custom_chart(self, ax):
    # Add your visualization logic
    pass
```

---

## Troubleshooting

**Issue**: "No CSV files found"
- **Solution**: Ensure CSV files are in `/data/` directory with `.csv` extension

**Issue**: "Missing required columns"
- **Solution**: Check CSV headers match `timestamp` and `kwh` exactly

**Issue**: Timestamp parsing errors
- **Solution**: Verify timestamp format is `YYYY-MM-DD HH:MM:SS` in CSV files

**Issue**: Visualization not displaying
- **Solution**: Check matplotlib backend, ensure display available, verify file path permissions

---

## Project Statistics

- **Code Lines**: ~750 (production code)
- **Classes**: 7 (DataIngestion, AggregationLogic, MeterReading, Building, BuildingManager, DashboardVisualizer, ReportGenerator)
- **Functions**: 20+ methods across classes
- **Data Records**: 84 meter readings
- **Output Artifacts**: 4 files
- **Execution Time**: ~1-2 seconds
- **Log Entries**: 20+ timestamped events

---

## Future Enhancements

1. **Real-time Updates**: Connect to live meter APIs
2. **Predictive Analytics**: Machine learning for consumption forecasting
3. **Interactive Dashboards**: Plotly/Dash for web interface
4. **Database Integration**: SQLite/PostgreSQL for larger datasets
5. **Anomaly Detection**: Alert on unusual consumption patterns
6. **Cost Analysis**: Calculate financial impact with rate schedules
7. **Benchmarking**: Compare against industry standards
8. **Export Formats**: PDF, Excel, web-ready HTML reports

---

**Created**: December 3, 2025
**Pipeline Version**: 1.0

### Author
- Sameer Mishra
- Manik Chauhan
- Lakshay Gupta 