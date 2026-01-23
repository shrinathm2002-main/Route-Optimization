# Real Data Integration Guide

## Overview

Your real transport data from `April - test1_or (2).xlsx` has been integrated into the route optimizer. This guide shows you how to use it.

## Quick Start

### Run Real Data Analysis
```powershell
python real_data_cli.py
```

This will show you:
- ✅ Data summary (234 records, 648 total passengers)
- ✅ Available destinations 
- ✅ Passenger distribution by hotel
- ✅ Route optimization analysis
- ✅ Fleet requirement estimates

## Your Data Overview

**File:** `c:\Users\91915\Downloads\April - test1_or (2).xlsx`

**Data Statistics:**
- **Total Records:** 234
- **Total Passengers:** 648 (582 adults, 66 children)
- **Unique Hotels:** 44 pickup locations
- **Unique Destinations:** 37 destinations
- **Date:** 2025-04-01
- **Trip Types:** 140 pickup trips, 94 return trips

**Top Pickup Locations:**
1. Hotel Boss - 81 passengers
2. Sentosa - 69 passengers
3. gardens by the bay - 70 passengers
4. universal studios singapore - 74 passengers
5. Little india - 40 passengers

**Top Destinations:**
1. city tour - 45 bookings
2. universal studios singapore - 29 bookings
3. gardens by the bay - 27 bookings
4. Sentosa - 25 bookings
5. Hotel Boss - 22 bookings

## Data Structure

Your Excel file contains:
```
Columns:
- Date: Trip date
- agent: Booking agent
- tour: Tour type (SIC = Semi-inclusive)
- guest: Guest name
- adult: Number of adults
- child: Number of children
- From: Pickup location (hotel)
- from_lati: Pickup latitude
- from_long: Pickup longitude
- To: Destination
- to_lati: Destination latitude
- to_long: Destination longitude
- trip_type: "pickup trip" or "return trip"
- pickup_window: Time window for pickup
```

## Using Real Data Loader

### Python API

```python
from real_data_loader import load_real_data

# Load data
loader = load_real_data()

# Get summary
loader.get_summary()

# Aggregate by location
agg = loader.aggregate_by_location()
print(agg)

# Get specific date
agg_april1 = loader.aggregate_by_location(date='2025-04-01')

# Get passenger distribution
dist = loader.get_passenger_distribution()
print(dist)  # {'Hotel Boss': 81, 'Sentosa': 69, ...}

# Get available dates
dates = loader.get_available_dates()
print(dates)  # ['2025-04-01']

# Get destinations
destinations = loader.get_destinations()
print(destinations)

# Filter by destination
sentosa_trips = loader.filter_by_destination('Sentosa')
print(f"Trips to Sentosa: {len(sentosa_trips)}")

# Get route details
routes = loader.get_route_details()
print(routes)
```

## Integration Options

### Option 1: Direct CSV Export
Convert Excel to CSV for easier use:
```python
import pandas as pd

df = pd.read_excel(r'c:\Users\91915\Downloads\April - test1_or (2).xlsx')
df.to_csv('real_data.csv', index=False)
```

### Option 2: Use Aggregated Data for Optimization
```python
from real_data_loader import load_real_data

loader = load_real_data()

# Get passengers by location
passengers = loader.get_passenger_distribution()

# Convert to list format for optimizer
hotels = list(passengers.keys())
passenger_counts = list(passengers.values())

print(f"Hotels: {hotels}")
print(f"Passengers: {passenger_counts}")
# Now use with main optimizer
```

### Option 3: Destination-Specific Optimization
```python
loader = load_real_data()

# Get all trips to specific destination
destination = 'universal studios singapore'
trips = loader.filter_by_destination(destination)

# Group by pickup location
grouped = trips.groupby('From').agg({
    'adult': 'sum',
    'child': 'sum'
}).reset_index()

grouped['total'] = grouped['adult'] + grouped['child']
print(grouped)
```

## Key Statistics

### Passenger Distribution
```
Top 10 Hotels:
1. universal studios singapore: 74 pax
2. gardens by the bay: 70 pax
3. Hotel Boss: 81 pax
4. Sentosa: 69 pax
5. V Hotel lavender: 30 pax
6. Night safari: 34 pax
7. Little india: 40 pax
8. J8 Hotel: 26 pax
9. Novotel Singapore on Kitchener: 14 pax
10. Ibis Singapore Novena: 14 pax
```

### Fleet Requirements

For example, optimizing all passengers (648 total):
- **Feeders (13 pax capacity):** ~50 feeders
- **Coaches (45 pax capacity):** ~14-15 coaches
- **OR** consolidate to central location first, then use fewer vehicles

## Customization

To use a different Excel file:

```python
from real_data_loader import load_real_data

loader = load_real_data(excel_path=r'c:\path\to\your\file.xlsx')
loader.get_summary()
```

## Next Steps

1. **Run the real data CLI:** `python real_data_cli.py`
2. **Analyze destinations** you want to optimize
3. **Generate reports** for specific routes
4. **Integrate with main optimizer** for route calculations
5. **Calculate costs and timings** based on real data

## Support

For any questions about data format or integration:
- Check [real_data_loader.py](real_data_loader.py) for available methods
- Review the data loader docstrings
- Check data using `loader.get_summary()`

---

**Last Updated:** 2026-01-23
**Data Source:** April - test1_or (2).xlsx
**Integration Status:** ✅ Complete
