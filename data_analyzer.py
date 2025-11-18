"""
Data Analysis with Distance Tracking
Analyzes temperature, humidity, distance over time
"""

import pandas as pd
from pathlib import Path
from datetime import datetime, timedelta
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt


class RealisticDataAnalyzer:
    """Analyzes historical data including distance measurements"""
    
    def __init__(self, data_directory="data/sensor_logs"):
        self.data_dir = Path(data_directory)
        self.all_data = None
    
    def load_all_data(self):
        """Load all CSV files from data directory"""
        csv_files = list(self.data_dir.glob("sensor_data_*.csv"))
        
        if not csv_files:
            print("No data files found!")
            return None
        
        print(f"Loading {len(csv_files)} file(s)...")
        
        dataframes = []
        for csv_file in csv_files:
            try:
                df = pd.read_csv(csv_file)
                df['timestamp'] = pd.to_datetime(df['timestamp'])
                dataframes.append(df)
            except Exception as e:
                print(f"Error loading {csv_file}: {e}")
        
        if dataframes:
            self.all_data = pd.concat(dataframes, ignore_index=True)
            self.all_data = self.all_data.sort_values('timestamp')
            print(f"Loaded {len(self.all_data)} records")
            return self.all_data
        
        return None
    
    def get_summary_statistics(self):
        """Get summary statistics for all sensors"""
        if self.all_data is None:
            self.load_all_data()
        
        if self.all_data is None:
            return None
        
        print("\n" + "="*60)
        print("SUMMARY STATISTICS")
        print("="*60)
        
        # Temperature
        if 'temperature' in self.all_data.columns:
            temp_data = self.all_data['temperature'].dropna()
            if len(temp_data) > 0:
                print("\nTEMPERATURE:")
                print(f"  Records: {len(temp_data)}")
                print(f"  Mean: {temp_data.mean():.2f} °C")
                print(f"  Std Dev: {temp_data.std():.2f} °C")
                print(f"  Min: {temp_data.min():.2f} °C")
                print(f"  Max: {temp_data.max():.2f} °C")
                print(f"  Range: {temp_data.max() - temp_data.min():.2f} °C")
        
        # Humidity
        if 'humidity' in self.all_data.columns:
            humid_data = self.all_data['humidity'].dropna()
            if len(humid_data) > 0:
                print("\nHUMIDITY:")
                print(f"  Records: {len(humid_data)}")
                print(f"  Mean: {humid_data.mean():.2f} %")
                print(f"  Std Dev: {humid_data.std():.2f} %")
                print(f"  Min: {humid_data.min():.2f} %")
                print(f"  Max: {humid_data.max():.2f} %")
                print(f"  Range: {humid_data.max() - humid_data.min():.2f} %")
        
        # Distance (water level indicator)
        distance_col = None
        if 'distance' in self.all_data.columns:
            distance_col = 'distance'
        elif 'value1' in self.all_data.columns:
            distance_col = 'value1'
        
        if distance_col:
            dist_data = self.all_data[distance_col].dropna()
            if len(dist_data) > 0:
                print("\nDISTANCE (Water Level Indicator):")
                print(f"  Records: {len(dist_data)}")
                print(f"  Mean: {dist_data.mean():.2f} cm")
                print(f"  Std Dev: {dist_data.std():.2f} cm")
                print(f"  Min: {dist_data.min():.2f} cm (Highest water)")
                print(f"  Max: {dist_data.max():.2f} cm (Lowest water)")
                print(f"  Range: {dist_data.max() - dist_data.min():.2f} cm")
        
        # Signal quality
        if 'snr' in self.all_data.columns:
            snr_data = self.all_data['snr'].dropna()
            if len(snr_data) > 0:
                print("\nSIGNAL QUALITY (SNR):")
                print(f"  Mean: {snr_data.mean():.2f} dB")
                print(f"  Min: {snr_data.min():.2f} dB")
                print(f"  Max: {snr_data.max():.2f} dB")
        
        # Time period
        print("\nDATA COLLECTION PERIOD:")
        print(f"  Start: {self.all_data['timestamp'].min()}")
        print(f"  End: {self.all_data['timestamp'].max()}")
        duration = self.all_data['timestamp'].max() - self.all_data['timestamp'].min()
        print(f"  Duration: {duration}")
        
        # Data sources
        print("\nDATA SOURCES:")
        print(f"  Unique senders: {self.all_data['sender_id'].nunique()}")
        for sender in self.all_data['sender_id'].unique():
            if pd.notna(sender):
                count = len(self.all_data[self.all_data['sender_id'] == sender])
                print(f"    {sender}: {count} records")
        
        return {
            'temperature': temp_data.describe() if len(temp_data) > 0 else None,
            'humidity': humid_data.describe() if 'humidity' in self.all_data.columns and len(humid_data) > 0 else None,
            'distance': dist_data.describe() if distance_col and len(dist_data) > 0 else None
        }
    
    def get_trends(self, hours=24):
        """Analyze trends over specified time period"""
        if self.all_data is None:
            self.load_all_data()
        
        if self.all_data is None:
            return None
        
        cutoff = datetime.now() - timedelta(hours=hours)
        recent = self.all_data[self.all_data['timestamp'] >= cutoff]
        
        print(f"\n" + "="*60)
        print(f"TRENDS (Last {hours} hours)")
        print("="*60)
        print(f"Records: {len(recent)}")
        
        if len(recent) < 2:
            print("Not enough recent data for trend analysis")
            return None
        
        trends = {}
        
        # Temperature trend
        if 'temperature' in recent.columns:
            temp = recent['temperature'].dropna()
            if len(temp) >= 2:
                change = temp.iloc[-1] - temp.iloc[0]
                direction = "↑" if change > 0 else "↓" if change < 0 else "→"
                trends['temperature'] = {
                    'start': temp.iloc[0],
                    'end': temp.iloc[-1],
                    'change': change,
                    'direction': direction
                }
                print(f"\nTemperature {direction}:")
                print(f"  Start: {temp.iloc[0]:.2f} °C")
                print(f"  Current: {temp.iloc[-1]:.2f} °C")
                print(f"  Change: {change:+.2f} °C")
        
        # Humidity trend
        if 'humidity' in recent.columns:
            humid = recent['humidity'].dropna()
            if len(humid) >= 2:
                change = humid.iloc[-1] - humid.iloc[0]
                direction = "↑" if change > 0 else "↓" if change < 0 else "→"
                trends['humidity'] = {
                    'start': humid.iloc[0],
                    'end': humid.iloc[-1],
                    'change': change,
                    'direction': direction
                }
                print(f"\nHumidity {direction}:")
                print(f"  Start: {humid.iloc[0]:.2f} %")
                print(f"  Current: {humid.iloc[-1]:.2f} %")
                print(f"  Change: {change:+.2f} %")
        
        # Distance/water level trend
        distance_col = 'distance' if 'distance' in recent.columns else 'value1' if 'value1' in recent.columns else None
        if distance_col:
            dist = recent[distance_col].dropna()
            if len(dist) >= 2:
                change = dist.iloc[-1] - dist.iloc[0]
                # Remember: lower distance = higher water level
                direction = "↓" if change > 0 else "↑" if change < 0 else "→"
                trends['distance'] = {
                    'start': dist.iloc[0],
                    'end': dist.iloc[-1],
                    'change': change,
                    'water_level_trend': direction
                }
                print(f"\nWater Level {direction}:")
                print(f"  Start distance: {dist.iloc[0]:.2f} cm")
                print(f"  Current distance: {dist.iloc[-1]:.2f} cm")
                print(f"  Change: {change:+.2f} cm")
                if change < 0:
                    print("  → Water level RISING")
                elif change > 0:
                    print("  → Water level FALLING")
        
        return trends
    
    def create_visualization(self, output_file="data/sensor_trends.png"):
        """Create visualization of sensor data over time"""
        if self.all_data is None:
            self.load_all_data()
        
        if self.all_data is None:
            return
        
        print(f"\n" + "="*60)
        print("CREATING VISUALIZATION")
        print("="*60)
        
        fig, axes = plt.subplots(3, 1, figsize=(12, 10))
        fig.suptitle('Water Quality Sensor Data Over Time', fontsize=16)
        
        # Temperature plot
        if 'temperature' in self.all_data.columns:
            temp_data = self.all_data[['timestamp', 'temperature']].dropna()
            if len(temp_data) > 0:
                axes[0].plot(temp_data['timestamp'], temp_data['temperature'], 
                           'b-', linewidth=2, label='Temperature')
                axes[0].set_ylabel('Temperature (°C)', fontsize=12)
                axes[0].axhline(y=10, color='r', linestyle='--', alpha=0.5, label='Min Safe (10°C)')
                axes[0].axhline(y=30, color='r', linestyle='--', alpha=0.5, label='Max Safe (30°C)')
                axes[0].legend()
                axes[0].grid(True, alpha=0.3)
                axes[0].set_title('Temperature', fontsize=14)
        
        # Humidity plot
        if 'humidity' in self.all_data.columns:
            humid_data = self.all_data[['timestamp', 'humidity']].dropna()
            if len(humid_data) > 0:
                axes[1].plot(humid_data['timestamp'], humid_data['humidity'], 
                           'g-', linewidth=2, label='Humidity')
                axes[1].set_ylabel('Humidity (%)', fontsize=12)
                axes[1].legend()
                axes[1].grid(True, alpha=0.3)
                axes[1].set_title('Humidity', fontsize=14)
        
        # Distance/water level plot
        distance_col = 'distance' if 'distance' in self.all_data.columns else 'value1' if 'value1' in self.all_data.columns else None
        if distance_col:
            dist_data = self.all_data[['timestamp', distance_col]].dropna()
            if len(dist_data) > 0:
                axes[2].plot(dist_data['timestamp'], dist_data[distance_col], 
                           'orange', linewidth=2, label='Distance to Water')
                axes[2].set_ylabel('Distance (cm)', fontsize=12)
                axes[2].set_xlabel('Time', fontsize=12)
                axes[2].legend()
                axes[2].grid(True, alpha=0.3)
                axes[2].set_title('Water Level (Lower distance = Higher water)', fontsize=14)
                axes[2].invert_yaxis()  # Invert so high water is at top
        
        plt.tight_layout()
        
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"\nVisualization saved to: {output_path}")
        
        return output_path
    
    def prepare_ml_dataset(self, output_file="data/ml_dataset.csv"):
        """Prepare dataset for machine learning"""
        if self.all_data is None:
            self.load_all_data()
        
        if self.all_data is None:
            return None
        
        print(f"\n" + "="*60)
        print("PREPARING ML DATASET")
        print("="*60)
        
        # Select relevant columns
        ml_columns = ['timestamp', 'temperature', 'humidity']
        
        # Add distance if available
        if 'distance' in self.all_data.columns:
            ml_columns.append('distance')
        elif 'value1' in self.all_data.columns:
            ml_columns.append('value1')
        
        ml_columns.extend(['snr', 'rssi'])
        
        # Filter to available columns
        available_cols = [col for col in ml_columns if col in self.all_data.columns]
        ml_data = self.all_data[available_cols].copy()
        
        # Remove rows with missing critical values
        ml_data = ml_data.dropna(subset=['temperature', 'humidity'])
        
        # Add time-based features
        ml_data['hour'] = ml_data['timestamp'].dt.hour
        ml_data['day_of_week'] = ml_data['timestamp'].dt.dayofweek
        ml_data['month'] = ml_data['timestamp'].dt.month
        
        # Add rolling averages (for trend detection)
        ml_data['temp_rolling_3'] = ml_data['temperature'].rolling(window=3, min_periods=1).mean()
        ml_data['humid_rolling_3'] = ml_data['humidity'].rolling(window=3, min_periods=1).mean()
        
        # Save
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        ml_data.to_csv(output_path, index=False)
        
        print(f"\nML dataset created:")
        print(f"  Records: {len(ml_data)}")
        print(f"  Features: {len(ml_data.columns)}")
        print(f"  Output: {output_path}")
        print(f"\nFeatures:")
        for col in ml_data.columns:
            print(f"  • {col}")
        
        return ml_data


def main():
    """Run comprehensive data analysis"""
    analyzer = RealisticDataAnalyzer()
    
    # Load data
    data = analyzer.load_all_data()
    
    if data is not None:
        # Summary statistics
        analyzer.get_summary_statistics()
        
        # Recent trends
        analyzer.get_trends(hours=24)
        
        # Create visualization
        try:
            analyzer.create_visualization()
        except Exception as e:
            print(f"Could not create visualization: {e}")
        
        # Prepare ML dataset
        analyzer.prepare_ml_dataset()
        
        print("\n" + "="*60)
        print("ANALYSIS COMPLETE")
        print("="*60)
        print("\nHistorized Data Includes:")
        print("  ✓ Temperature (used in decision)")
        print("  ✓ Humidity (used in decision)")
        print("  ✓ Distance (logged only, not in decision)")
        print("  ✓ Signal quality (SNR, RSSI)")
        print("  ✓ Timestamps")


if __name__ == "__main__":
    main()