"""
Real data loader for Singapore transport optimization.

Loads actual tour/transport data from Excel file and converts it
to the format required by the route optimizer.
"""

import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
from datetime import time

class RealDataLoader:
    """Load and process real transport data from Excel file."""
    
    def __init__(self, excel_path: str):
        """
        Initialize loader with Excel file path.
        
        Args:
            excel_path: Path to Excel file containing real data
        """
        self.excel_path = excel_path
        self.df = None
        self.load_data()
    
    def load_data(self):
        """Load Excel file into DataFrame."""
        try:
            self.df = pd.read_excel(self.excel_path)
            print(f"[OK] Loaded {len(self.df)} records from Excel")
            print(f"Columns: {self.df.columns.tolist()}")
        except Exception as e:
            print(f"[ERROR] Failed to load Excel file: {e}")
            raise
    
    def get_summary(self):
        """Print data summary."""
        print("\n" + "="*80)
        print("  REAL DATA SUMMARY")
        print("="*80)
        print(f"Total records: {len(self.df)}")
        print(f"Date range: {self.df['Date'].min()} to {self.df['Date'].max()}")
        print(f"\nTrip Types:")
        print(self.df['trip_type'].value_counts())
        print(f"\nTop 10 Pickup Locations:")
        print(self.df['From'].value_counts().head(10))
        print(f"\nTop 10 Dropoff Locations:")
        print(self.df['To'].value_counts().head(10))
        print(f"\nTotal Passengers (Adult + Child):")
        total_adult = self.df['adult'].sum()
        total_child = self.df['child'].sum()
        print(f"  Adults: {total_adult}")
        print(f"  Children: {total_child}")
        print(f"  TOTAL: {total_adult + total_child}")
        print("="*80 + "\n")
    
    def get_locations_from_data(self) -> Dict[str, Dict[str, float]]:
        """
        Extract unique locations and coordinates from data.
        
        Returns:
            Dictionary of locations with latitude/longitude
        """
        locations = {}
        
        # Get pickup locations
        for _, row in self.df.iterrows():
            from_loc = row['From']
            if from_loc not in locations:
                locations[from_loc] = {
                    "latitude": float(row['from_lati']),
                    "longitude": float(row['from_long']),
                    "type": "pickup"
                }
            
            # Get dropoff locations
            to_loc = row['To']
            if to_loc not in locations:
                locations[to_loc] = {
                    "latitude": float(row['to_lati']),
                    "longitude": float(row['to_long']),
                    "type": "dropoff"
                }
        
        print(f"[OK] Extracted {len(locations)} unique locations")
        return locations
    
    def aggregate_by_location(self, date: str = None) -> pd.DataFrame:
        """
        Aggregate passenger count by pickup location.
        
        Args:
            date: Optional specific date (format: 'YYYY-MM-DD')
        
        Returns:
            DataFrame with aggregated passenger counts
        """
        data = self.df.copy()
        
        # Filter by date if provided
        if date:
            date_obj = pd.to_datetime(date).date()
            data = data[data['Date'].dt.date == date_obj]
        
        # Aggregate by From location
        aggregated = data.groupby('From').agg({
            'adult': 'sum',
            'child': 'sum',
            'from_lati': 'first',
            'from_long': 'first'
        }).reset_index()
        
        aggregated['total_passengers'] = aggregated['adult'] + aggregated['child']
        aggregated = aggregated[['From', 'total_passengers', 'adult', 'child', 
                                 'from_lati', 'from_long']]
        aggregated.columns = ['Hotel', 'Total', 'Adults', 'Children', 'Latitude', 'Longitude']
        
        return aggregated
    
    def get_passenger_distribution(self, date: str = None) -> Dict:
        """
        Get passenger distribution by location for optimization.
        
        Args:
            date: Optional specific date
        
        Returns:
            Dictionary with location -> passenger count mapping
        """
        agg = self.aggregate_by_location(date)
        return dict(zip(agg['Hotel'], agg['Total']))
    
    def get_available_dates(self) -> List[str]:
        """Get list of unique dates in data."""
        dates = self.df['Date'].dt.date.unique()
        return sorted([str(d) for d in dates])
    
    def get_destinations(self) -> List[str]:
        """Get list of unique destinations."""
        return sorted(self.df['To'].unique().tolist())
    
    def filter_by_destination(self, destination: str) -> pd.DataFrame:
        """
        Filter data by specific destination.
        
        Args:
            destination: Destination name
        
        Returns:
            Filtered DataFrame
        """
        return self.df[self.df['To'] == destination]
    
    def get_route_details(self, date: str = None) -> pd.DataFrame:
        """
        Get detailed route information.
        
        Args:
            date: Optional specific date
        
        Returns:
            DataFrame with all route details
        """
        data = self.df.copy()
        
        if date:
            date_obj = pd.to_datetime(date).date()
            data = data[data['Date'].dt.date == date_obj]
        
        # Add total passengers
        data['total_passengers'] = data['adult'] + data['child']
        
        return data[['Date', 'agent', 'From', 'To', 'adult', 'child', 
                    'total_passengers', 'from_lati', 'from_long', 
                    'to_lati', 'to_long', 'pickup_window']]
    
    def parse_time(self, time_str: str) -> datetime.time:
        """
        Parse time string from pickup_window (e.g., '08:00 AM' from '08:00 AM - 08:30 AM').
        
        Args:
            time_str: Time string in format "HH:MM AM/PM"
        
        Returns:
            datetime.time object
        """
        try:
            return datetime.strptime(time_str.strip(), "%I:%M %p").time()
        except:
            return None
    
    def get_pickup_windows(self) -> Dict[str, Tuple[time, time]]:
        """
        Extract all unique pickup windows and parse start/end times.
        
        Returns:
            Dictionary with window as key and (start_time, end_time) as value
        """
        windows = {}
        for window in self.df['pickup_window'].unique():
            if pd.isna(window):
                continue
            parts = str(window).split(' - ')
            if len(parts) == 2:
                start_time = self.parse_time(parts[0])
                end_time = self.parse_time(parts[1])
                windows[str(window)] = (start_time, end_time)
        
        return windows
    
    def get_passengers_by_pickup_time(self) -> pd.DataFrame:
        """
        Get passenger count aggregated by pickup window/time.
        
        Returns:
            DataFrame with pickup window and passenger count
        """
        time_agg = self.df.copy()
        time_agg['total_passengers'] = time_agg['adult'] + time_agg['child']
        
        result = time_agg.groupby('pickup_window').agg({
            'total_passengers': 'sum',
            'adult': 'sum',
            'child': 'sum'
        }).reset_index()
        
        # Add start and end times
        result['start_time'] = result['pickup_window'].apply(
            lambda x: self.parse_time(str(x).split(' - ')[0]) if pd.notna(x) else None
        )
        result['end_time'] = result['pickup_window'].apply(
            lambda x: self.parse_time(str(x).split(' - ')[1]) if pd.notna(x) else None
        )
        
        return result.sort_values('start_time')
    
    def get_route_details_with_timing(self, destination: str = None) -> pd.DataFrame:
        """
        Get detailed route information with timing from dataset.
        
        Args:
            destination: Optional specific destination filter
        
        Returns:
            DataFrame with all route details and parsed times
        """
        data = self.df.copy()
        
        if destination:
            data = data[data['To'] == destination]
        
        data['total_passengers'] = data['adult'] + data['child']
        
        # Parse times
        data['start_time'] = data['pickup_window'].apply(
            lambda x: self.parse_time(str(x).split(' - ')[0]) if pd.notna(x) else None
        )
        data['end_time'] = data['pickup_window'].apply(
            lambda x: self.parse_time(str(x).split(' - ')[1]) if pd.notna(x) else None
        )
        
        return data[['Date', 'agent', 'From', 'To', 'adult', 'child',
                    'total_passengers', 'from_lati', 'from_long',
                    'to_lati', 'to_long', 'pickup_window', 
                    'start_time', 'end_time']]


def load_real_data(excel_path: str = None) -> RealDataLoader:
    """
    Convenience function to load real data.
    
    Args:
        excel_path: Path to Excel file (uses default if not provided)
    
    Returns:
        RealDataLoader instance
    """
    if excel_path is None:
        excel_path = r"c:\Users\91915\Downloads\April - test1_or (2).xlsx"
    
    return RealDataLoader(excel_path)


if __name__ == "__main__":
    # Test the loader
    loader = load_real_data()
    loader.get_summary()
    
    # Show available dates
    dates = loader.get_available_dates()
    print(f"\nAvailable dates: {dates[:5]} ... (total: {len(dates)})")
    
    # Show destinations
    dests = loader.get_destinations()
    print(f"\nDestinations: {dests}")
    
    # Show aggregated data for first date
    first_date = dates[0]
    print(f"\nPassenger distribution for {first_date}:")
    agg = loader.aggregate_by_location(first_date)
    print(agg.to_string(index=False))
    
    # Show pickup window information
    print(f"\n\nPickup Windows in Dataset:")
    print(loader.get_pickup_windows())
    
    # Show timing distribution
    print(f"\n\nPassengers by Pickup Time:")
    time_dist = loader.get_passengers_by_pickup_time()
    print(time_dist)
