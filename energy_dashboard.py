"""Name-Sameer Mishra
   Roll No.- 2501420044"""

"""
Energy Dashboard Pipeline
Comprehensive analysis of campus electricity usage with data ingestion, 
aggregation, OOP modeling, visualization, and reporting.
"""

import os
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.dates import DateFormatter
import matplotlib.dates as mdates


# ============================================================================
# LOGGING SETUP
# ============================================================================

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('energy_dashboard.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


# ============================================================================
# TASK 1: DATA INGESTION AND VALIDATION
# ============================================================================

class DataIngestion:
    """Handles reading and validating CSV files from data directory."""
    
    def __init__(self, data_dir: str = 'data'):
        self.data_dir = Path(data_dir)
        self.df_combined = None
        self.invalid_files = []
        
    def ingest_all_csv_files(self) -> pd.DataFrame:
        """
        Read all CSV files from data directory and combine into single DataFrame.
        
        Returns:
            pd.DataFrame: Combined dataframe with all building data
        """
        dfs = []
        
        if not self.data_dir.exists():
            logger.error(f"Data directory not found: {self.data_dir}")
            return pd.DataFrame()
        
        csv_files = list(self.data_dir.glob('*.csv'))
        
        if not csv_files:
            logger.warning(f"No CSV files found in {self.data_dir}")
            return pd.DataFrame()
        
        logger.info(f"Found {len(csv_files)} CSV files to process")
        
        for csv_file in csv_files:
            try:
                logger.info(f"Processing: {csv_file.name}")
                
                # Read CSV with error handling
                df = pd.read_csv(csv_file, on_bad_lines='skip')
                
                # Validate required columns
                if 'timestamp' not in df.columns or 'kwh' not in df.columns:
                    logger.error(f"Invalid schema in {csv_file.name}. Missing required columns.")
                    self.invalid_files.append(str(csv_file))
                    continue
                
                # Add building name metadata
                building_name = csv_file.stem.replace('building_', '')
                df['building'] = building_name
                
                # Convert timestamp to datetime
                df['timestamp'] = pd.to_datetime(df['timestamp'])
                
                dfs.append(df)
                logger.info(f"Successfully loaded {len(df)} records from {csv_file.name}")
                
            except FileNotFoundError:
                logger.error(f"File not found: {csv_file}")
                self.invalid_files.append(str(csv_file))
            except Exception as e:
                logger.error(f"Error processing {csv_file.name}: {str(e)}")
                self.invalid_files.append(str(csv_file))
        
        if dfs:
            self.df_combined = pd.concat(dfs, ignore_index=True)
            logger.info(f"Combined dataframe created with {len(self.df_combined)} total records")
        else:
            logger.error("No valid CSV files could be loaded")
            self.df_combined = pd.DataFrame()
        
        if self.invalid_files:
            logger.warning(f"Invalid files encountered: {self.invalid_files}")
        
        return self.df_combined


# ============================================================================
# TASK 2: CORE AGGREGATION LOGIC
# ============================================================================

class AggregationLogic:
    """Handles time-series and categorical aggregations."""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self.df['timestamp'] = pd.to_datetime(self.df['timestamp'])
        self.df = self.df.sort_values('timestamp')
        
    def calculate_daily_totals(self) -> pd.DataFrame:
        """
        Calculate total daily consumption.
        
        Returns:
            pd.DataFrame: Daily totals with timestamp and kwh columns
        """
        self.df['date'] = self.df['timestamp'].dt.date
        daily_totals = self.df.groupby('date')['kwh'].sum().reset_index()
        daily_totals.columns = ['date', 'daily_kwh']
        logger.info(f"Calculated daily totals for {len(daily_totals)} days")
        return daily_totals
    
    def calculate_weekly_aggregates(self) -> pd.DataFrame:
        """
        Calculate total weekly consumption.
        
        Returns:
            pd.DataFrame: Weekly totals with week starting date
        """
        self.df['week'] = self.df['timestamp'].dt.isocalendar().week
        self.df['year'] = self.df['timestamp'].dt.isocalendar().year
        weekly_totals = self.df.groupby(['year', 'week'])['kwh'].sum().reset_index()
        weekly_totals.columns = ['year', 'week', 'weekly_kwh']
        logger.info(f"Calculated weekly aggregates for {len(weekly_totals)} weeks")
        return weekly_totals
    
    def building_wise_summary(self) -> pd.DataFrame:
        """
        Create summary statistics per building.
        
        Returns:
            pd.DataFrame: Building summary with mean, min, max, total
        """
        summary = self.df.groupby('building')['kwh'].agg(
            mean_consumption='mean',
            min_consumption='min',
            max_consumption='max',
            total_consumption='sum',
            reading_count='count'
        ).reset_index()
        
        logger.info(f"Building-wise summary created for {len(summary)} buildings")
        return summary


# ============================================================================
# TASK 3: OBJECT-ORIENTED MODELING
# ============================================================================

class MeterReading:
    """Represents a single meter reading."""
    
    def __init__(self, timestamp: datetime, kwh: float):
        self.timestamp = timestamp
        self.kwh = kwh
    
    def __repr__(self):
        return f"MeterReading(timestamp={self.timestamp}, kwh={self.kwh})"


class Building:
    """Represents a campus building with meter readings."""
    
    def __init__(self, name: str):
        self.name = name
        self.meter_readings: List[MeterReading] = []
    
    def add_reading(self, timestamp: datetime, kwh: float):
        """Add a meter reading to this building."""
        reading = MeterReading(timestamp, kwh)
        self.meter_readings.append(reading)
    
    def calculate_total_consumption(self) -> float:
        """Calculate total consumption for this building."""
        return sum(reading.kwh for reading in self.meter_readings)
    
    def calculate_average_consumption(self) -> float:
        """Calculate average consumption per reading."""
        if not self.meter_readings:
            return 0
        return self.calculate_total_consumption() / len(self.meter_readings)
    
    def get_peak_reading(self) -> Optional[MeterReading]:
        """Get the meter reading with highest consumption."""
        if not self.meter_readings:
            return None
        return max(self.meter_readings, key=lambda r: r.kwh)
    
    def generate_report(self) -> str:
        """Generate a text report for this building."""
        total = self.calculate_total_consumption()
        avg = self.calculate_average_consumption()
        peak = self.get_peak_reading()
        
        report = f"""
Building: {self.name}
  Total Consumption: {total:.2f} kWh
  Average per Reading: {avg:.2f} kWh
  Peak Reading: {peak.kwh:.2f} kWh (at {peak.timestamp})
  Total Readings: {len(self.meter_readings)}
"""
        return report


class BuildingManager:
    """Manages multiple building objects."""
    
    def __init__(self):
        self.buildings: Dict[str, Building] = {}
    
    def add_building(self, building: Building):
        """Add a building to the manager."""
        self.buildings[building.name] = building
    
    def populate_from_dataframe(self, df: pd.DataFrame):
        """Populate buildings from a dataframe."""
        for building_name in df['building'].unique():
            building_data = df[df['building'] == building_name]
            building = Building(building_name)
            
            for _, row in building_data.iterrows():
                building.add_reading(row['timestamp'], row['kwh'])
            
            self.add_building(building)
        
        logger.info(f"BuildingManager populated with {len(self.buildings)} buildings")
    
    def get_all_reports(self) -> str:
        """Generate reports for all buildings."""
        reports = "\n" + "="*60 + "\nBUILDING REPORTS\n" + "="*60
        for building in self.buildings.values():
            reports += building.generate_report()
        return reports
    
    def get_summary(self) -> Dict:
        """Get summary statistics for all buildings."""
        summary = {}
        for name, building in self.buildings.items():
            summary[name] = {
                'total': building.calculate_total_consumption(),
                'average': building.calculate_average_consumption(),
                'peak': building.get_peak_reading().kwh if building.get_peak_reading() else 0,
                'readings': len(building.meter_readings)
            }
        return summary


# ============================================================================
# TASK 4: VISUAL OUTPUT WITH MATPLOTLIB
# ============================================================================

class DashboardVisualizer:
    """Creates multi-chart visualizations."""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self.df['timestamp'] = pd.to_datetime(self.df['timestamp'])
    
    def create_dashboard(self, output_path: str = 'output/dashboard.png'):
        """
        Create a unified dashboard with 3 visualizations.
        
        Args:
            output_path: Path to save the dashboard PNG
        """
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Campus Energy Consumption Dashboard', fontsize=16, fontweight='bold')
        
        # 1. Trend Line - Daily consumption over time
        self._plot_trend_line(axes[0, 0])
        
        # 2. Bar Chart - Average weekly usage across buildings
        self._plot_building_comparison(axes[0, 1])
        
        # 3. Scatter Plot - Peak-hour consumption
        self._plot_peak_hour_scatter(axes[1, 0])
        
        # 4. Time-of-day heatmap
        self._plot_hourly_heatmap(axes[1, 1])
        
        plt.tight_layout()
        
        # Create output directory if it doesn't exist
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        logger.info(f"Dashboard saved to {output_path}")
        plt.close()
    
    def _plot_trend_line(self, ax):
        """Plot daily consumption trend for all buildings."""
        daily_data = self.df.groupby(self.df['timestamp'].dt.date)['kwh'].sum()
        daily_data.index = pd.to_datetime(daily_data.index)
        
        ax.plot(daily_data.index, daily_data.values, marker='o', linewidth=2, markersize=6)
        ax.set_title('Daily Campus Consumption Trend', fontweight='bold')
        ax.set_xlabel('Date')
        ax.set_ylabel('Total kWh')
        ax.grid(True, alpha=0.3)
        ax.xaxis.set_major_formatter(DateFormatter('%m-%d'))
        ax.xaxis.set_major_locator(mdates.DayLocator(interval=1))
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
    
    def _plot_building_comparison(self, ax):
        """Plot average consumption by building."""
        building_avg = self.df.groupby('building')['kwh'].mean().sort_values(ascending=False)
        
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A']
        ax.bar(building_avg.index, building_avg.values, color=colors[:len(building_avg)])
        ax.set_title('Average Consumption by Building', fontweight='bold')
        ax.set_xlabel('Building')
        ax.set_ylabel('Average kWh per Reading')
        ax.grid(True, alpha=0.3, axis='y')
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
    
    def _plot_peak_hour_scatter(self, ax):
        """Plot peak hour consumption by building."""
        self.df['hour'] = self.df['timestamp'].dt.hour
        
        for building in self.df['building'].unique():
            building_data = self.df[self.df['building'] == building]
            ax.scatter(building_data['hour'], building_data['kwh'], 
                      label=building, alpha=0.6, s=100)
        
        ax.set_title('Hourly Consumption Pattern by Building', fontweight='bold')
        ax.set_xlabel('Hour of Day')
        ax.set_ylabel('kWh')
        ax.legend()
        ax.grid(True, alpha=0.3)
        ax.set_xticks(range(0, 24, 2))
    
    def _plot_hourly_heatmap(self, ax):
        """Plot hourly consumption heatmap."""
        self.df['hour'] = self.df['timestamp'].dt.hour
        self.df['date'] = self.df['timestamp'].dt.date
        
        pivot_data = self.df.pivot_table(
            values='kwh',
            index='hour',
            columns='date',
            aggfunc='mean'
        )
        
        im = ax.imshow(pivot_data, aspect='auto', cmap='YlOrRd', interpolation='nearest')
        ax.set_title('Hourly Consumption Heatmap', fontweight='bold')
        ax.set_xlabel('Date')
        ax.set_ylabel('Hour of Day')
        ax.set_yticks(range(0, 24, 2))
        ax.set_yticklabels(range(0, 24, 2))
        plt.colorbar(im, ax=ax, label='kWh')


# ============================================================================
# TASK 5: PERSISTENCE AND EXECUTIVE SUMMARY
# ============================================================================

class ReportGenerator:
    """Generates text and CSV reports."""
    
    def __init__(self, df: pd.DataFrame, building_manager: BuildingManager):
        self.df = df.copy()
        self.df['timestamp'] = pd.to_datetime(self.df['timestamp'])
        self.building_manager = building_manager
    
    def export_cleaned_data(self, output_path: str = 'output/cleaned_energy_data.csv'):
        """Export cleaned and processed dataset."""
        output_df = self.df.sort_values('timestamp')
        output_df.to_csv(output_path, index=False)
        logger.info(f"Cleaned data exported to {output_path}")
    
    def export_building_summary(self, output_path: str = 'output/building_summary.csv'):
        """Export summary statistics by building."""
        summary_data = self.building_manager.get_summary()
        summary_df = pd.DataFrame(summary_data).T
        summary_df.index.name = 'building'
        summary_df.to_csv(output_path)
        logger.info(f"Building summary exported to {output_path}")
    
    def generate_executive_summary(self, output_path: str = 'output/summary.txt') -> str:
        """
        Generate comprehensive executive summary report.
        
        Returns:
            str: The generated report text
        """
        # Calculate key metrics
        total_campus_consumption = self.df['kwh'].sum()
        total_readings = len(self.df)
        
        building_totals = self.df.groupby('building')['kwh'].sum().sort_values(ascending=False)
        highest_consuming_building = building_totals.index[0]
        highest_consumption = building_totals.iloc[0]
        
        # Peak load analysis
        peak_row = self.df.loc[self.df['kwh'].idxmax()]
        peak_load_time = peak_row['timestamp']
        peak_building = peak_row['building']
        peak_value = peak_row['kwh']
        
        # Hourly analysis
        self.df['hour'] = self.df['timestamp'].dt.hour
        hourly_avg = self.df.groupby('hour')['kwh'].mean()
        peak_hour = hourly_avg.idxmax()
        peak_hour_consumption = hourly_avg.max()
        
        # Daily analysis
        daily_totals = self.df.groupby(self.df['timestamp'].dt.date)['kwh'].sum()
        avg_daily = daily_totals.mean()
        
        # Generate report
        report = f"""
{'='*70}
CAMPUS ENERGY CONSUMPTION EXECUTIVE SUMMARY
Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
{'='*70}

OVERALL CONSUMPTION METRICS
{'='*70}
Total Campus Consumption:        {total_campus_consumption:,.2f} kWh
Total Meter Readings:            {total_readings:,}
Average Daily Consumption:       {avg_daily:,.2f} kWh
Date Range:                      {self.df['timestamp'].min().date()} to {self.df['timestamp'].max().date()}

TOP CONSUMING BUILDING
{'='*70}
Building Name:                   {highest_consuming_building}
Total Consumption:               {highest_consumption:,.2f} kWh
Percentage of Total:             {(highest_consumption/total_campus_consumption)*100:.1f}%

PEAK LOAD ANALYSIS
{'='*70}
Peak Single Reading:             {peak_value:.2f} kWh
Peak Timestamp:                  {peak_load_time}
Peak Building:                   {peak_building}
Peak Hour of Day:                {peak_hour:02d}:00 (Avg: {peak_hour_consumption:.2f} kWh)

BUILDING BREAKDOWN
{'='*70}
"""
        
        for building, total in building_totals.items():
            percentage = (total / total_campus_consumption) * 100
            report += f"{building:20} {total:15,.2f} kWh ({percentage:5.1f}%)\n"
        
        report += f"""
TRENDS AND OBSERVATIONS
{'='*70}
• Peak consumption occurs during {peak_hour:02d}:00 hours
• Highest-consuming building is {highest_consuming_building} with {(building_totals.iloc[0]/total_campus_consumption)*100:.1f}% of total usage
• Average daily consumption stabilizes around {avg_daily:,.2f} kWh
• Data spans {(self.df['timestamp'].max() - self.df['timestamp'].min()).days} days

RECOMMENDATIONS
{'='*70}
1. Focus energy conservation efforts on {highest_consuming_building} building
2. Investigate peak load at {peak_hour:02d}:00 hours for optimization opportunities
3. Monitor daily consumption trends for seasonal patterns
4. Consider load balancing strategies during peak hours

GENERATED BY: Energy Dashboard Pipeline
{'='*70}
"""
        
        # Save report to file
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w') as f:
            f.write(report)
        
        logger.info(f"Executive summary saved to {output_path}")
        return report


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """Execute the complete energy dashboard pipeline."""
    
    logger.info("="*70)
    logger.info("STARTING ENERGY DASHBOARD PIPELINE")
    logger.info("="*70)
    
    # Task 1: Data Ingestion
    logger.info("\n[TASK 1] Data Ingestion and Validation")
    logger.info("-"*70)
    ingestion = DataIngestion('data')
    df = ingestion.ingest_all_csv_files()
    
    if df.empty:
        logger.error("No data to process. Exiting.")
        return
    
    # Task 2: Aggregation Logic
    logger.info("\n[TASK 2] Core Aggregation Logic")
    logger.info("-"*70)
    aggregator = AggregationLogic(df)
    daily_totals = aggregator.calculate_daily_totals()
    weekly_totals = aggregator.calculate_weekly_aggregates()
    building_summary = aggregator.building_wise_summary()
    
    logger.info("\nDaily Totals Sample:")
    logger.info(daily_totals.head())
    logger.info("\nBuilding Summary:")
    logger.info(building_summary)
    
    # Task 3: OOP Modeling
    logger.info("\n[TASK 3] Object-Oriented Modeling")
    logger.info("-"*70)
    manager = BuildingManager()
    manager.populate_from_dataframe(df)
    
    print(manager.get_all_reports())
    
    # Task 4: Visualization
    logger.info("\n[TASK 4] Visual Output with Matplotlib")
    logger.info("-"*70)
    visualizer = DashboardVisualizer(df)
    visualizer.create_dashboard('output/dashboard.png')
    
    # Task 5: Persistence and Reporting
    logger.info("\n[TASK 5] Persistence and Executive Summary")
    logger.info("-"*70)
    reporter = ReportGenerator(df, manager)
    reporter.export_cleaned_data('output/cleaned_energy_data.csv')
    reporter.export_building_summary('output/building_summary.csv')
    summary_report = reporter.generate_executive_summary('output/summary.txt')
    
    # Print summary to console
    print(summary_report)
    
    logger.info("\n" + "="*70)
    logger.info("ENERGY DASHBOARD PIPELINE COMPLETED SUCCESSFULLY")
    logger.info("="*70)
    logger.info("Output files generated:")
    logger.info("  - output/dashboard.png (visualization)")
    logger.info("  - output/cleaned_energy_data.csv (processed data)")
    logger.info("  - output/building_summary.csv (summary statistics)")
    logger.info("  - output/summary.txt (executive report)")


if __name__ == '__main__':
    main()
