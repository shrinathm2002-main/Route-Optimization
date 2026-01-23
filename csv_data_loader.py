"""
CSV data loader for Singapore transport optimization.

Loads tour/transport data from CSV file and provides the same interface as Excel loader.
"""

import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
from datetime import time
from pathlib import Path

class CSVDataLoader:
    """Load and process transport data from CSV file."""
    
    def __init__(self, csv_path: str):
        """
        Initialize loader with CSV file path.
        
        Args:
            csv_path: Path to CSV file containing data
        """
        self.csv_path = csv_path
        self.df = None
        self.load_data()
    
    def load_data(self):
        """Load CSV file into DataFrame."""
        try:
            self.df = pd.read_csv(self.csv_path)
            print(f"[OK] Loaded {len(self.df)} records from CSV")
            print(f"Columns: {self.df.columns.tolist()}")
        except Exception as e:
            print(f"[ERROR] Failed to load CSV file: {e}")
            raise
    
    def get_summary(self):
        """Print data summary."""
        print("\n" + "="*80)
        print("  CSV DATA SUMMARY")
        print("="*80)
        print(f"Total records: {len(self.df)}")
        
        if 'Date' in self.df.columns:
            print(f"Date range: {self.df['Date'].min()} to {self.df['Date'].max()}")
        
        if 'trip_type' in self.df.columns:
            print(f"\nTrip Types:")
            print(self.df['trip_type'].value_counts())
        
        if 'From' in self.df.columns:
            print(f"\nTop 10 Pickup Locations:")
            print(self.df['From'].value_counts().head(10))
        
        if 'To' in self.df.columns:
            print(f"\nTop 10 Dropoff Locations:")
            print(self.df['To'].value_counts().head(10))
        
        if 'adult' in self.df.columns and 'child' in self.df.columns:
            total_adults = self.df['adult'].sum()
            total_children = self.df['child'].sum()
            total_passengers = total_adults + total_children
            print(f"\nTotal Passengers (Adult + Child):")
            print(f"  Adults: {int(total_adults)}")
            print(f"  Children: {int(total_children)}")
            print(f"  TOTAL: {int(total_passengers)}")
        
        print("="*80 + "\n")
    
    def get_all_destinations(self) -> List[str]:
        """Get all unique destinations."""
        if 'To' in self.df.columns:
            return sorted(self.df['To'].unique().tolist())
        return []
    
    def get_passengers_by_destination(self, destination: str) -> int:
        """Get total passengers for a destination."""
        if 'To' in self.df.columns:
            return len(self.df[self.df['To'] == destination])
        return 0
    
    def get_pickup_windows(self) -> Dict[str, Dict]:
        """Get all pickup windows with timing details."""
        windows = {}
        
        if 'pickup_window' not in self.df.columns:
            return windows
        
        for window in self.df['pickup_window'].unique():
            if pd.isna(window):
                continue
            
            window_data = self.df[self.df['pickup_window'] == window]
            windows[window] = {
                'count': len(window_data),
                'destinations': window_data['To'].unique().tolist(),
                'start_time': self.parse_time(str(window).split('-')[0].strip()),
                'end_time': self.parse_time(str(window).split('-')[1].strip()) if '-' in str(window) else None,
            }
        
        return windows
    
    def parse_time(self, time_str: str) -> str:
        """Parse time string (e.g., '08:00 AM')."""
        try:
            return time_str.strip()
        except:
            return time_str
    
    def get_route_summary(self) -> List[Dict]:
        """Get route summary for all origin-destination pairs."""
        routes = []
        
        if 'From' not in self.df.columns or 'To' not in self.df.columns:
            return routes
        
        route_data = self.df.groupby(['From', 'To']).agg({
            'adult': 'sum',
            'child': 'sum',
            'from_lati': 'first',
            'from_long': 'first',
            'to_lati': 'first',
            'to_long': 'first',
            'pickup_window': lambda x: list(x.unique())
        }).reset_index()
        
        route_data['total_passengers'] = route_data['adult'] + route_data['child']
        
        for idx, row in route_data.iterrows():
            routes.append({
                'origin': row['From'],
                'destination': row['To'],
                'adults': int(row['adult']),
                'children': int(row['child']),
                'total_passengers': int(row['total_passengers']),
                'origin_lat': row['from_lati'],
                'origin_lon': row['from_long'],
                'dest_lat': row['to_lati'],
                'dest_lon': row['to_long'],
                'pickup_windows': row['pickup_window']
            })
        
        return sorted(routes, key=lambda x: x['total_passengers'], reverse=True)
    
    def get_route_details_with_timing(self) -> List[Dict]:
        """Get detailed route information with timing."""
        routes = self.get_route_summary()
        
        for route in routes:
            route['timing'] = self.df[
                (self.df['From'] == route['origin']) & 
                (self.df['To'] == route['destination'])
            ]['pickup_window'].unique().tolist()
        
        return routes


def load_csv_data(csv_path: str = None) -> CSVDataLoader:
    """
    Load CSV data with optional path override.
    
    Args:
        csv_path: Path to CSV file (uses default if not provided)
    
    Returns:
        CSVDataLoader instance
    """
    if csv_path is None:
        csv_path = r"c:\Users\91915\route_optimizer\transport_data.csv"
    
    return CSVDataLoader(csv_path)


if __name__ == "__main__":
    loader = load_csv_data()
    loader.get_summary()
    
    print("\nDESTINATIONS:")
    for dest in loader.get_all_destinations()[:10]:
        count = loader.get_passengers_by_destination(dest)
        print(f"  {dest}: {count} passengers")
