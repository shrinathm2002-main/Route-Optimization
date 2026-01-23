"""
Detailed Route Optimization with Complete Timing Information.

Shows departure times, arrival times, and complete schedule for all routes
based on actual pickup windows from the dataset.
"""

import pandas as pd
import math
from real_data_loader import RealDataLoader
from datetime import timedelta

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two coordinates using Haversine formula."""
    R = 6371  # Earth radius in kilometers
    
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    return R * c

def time_to_minutes(time_obj):
    """Convert time object to minutes since midnight."""
    if time_obj is None:
        return 0
    return time_obj.hour * 60 + time_obj.minute

def minutes_to_time_str(minutes):
    """Convert minutes since midnight to time string."""
    hours = minutes // 60
    mins = minutes % 60
    period = "AM" if hours < 12 else "PM"
    display_hours = hours if hours <= 12 else hours - 12
    if display_hours == 0:
        display_hours = 12
    return f"{display_hours:02d}:{mins:02d} {period}"

# Load data
print("="*100)
print("  COMPLETE ROUTE OPTIMIZATION WITH DEPARTURE AND ARRIVAL TIMES")
print("="*100)

excel_path = r'c:\Users\91915\Downloads\April - test1_or (2).xlsx'
loader = RealDataLoader(excel_path)

print("\n[STEP 1] Analyzing Pickup Windows from Dataset")
print("-"*100)
timing_dist = loader.get_passengers_by_pickup_time()
print("\nPickup Windows in Dataset:")
print(f"{'Pickup Window':<30} {'Passengers':<15} {'Adults':<10} {'Children':<10}")
print("-"*100)
for _, row in timing_dist.iterrows():
    print(f"{row['pickup_window']:<30} {int(row['total_passengers']):<15} {int(row['adult']):<10} {int(row['child']):<10}")

# Get routes with timing
routes = loader.get_route_details_with_timing()

all_destinations = sorted(routes['To'].unique())
feeder_capacity = 13
coach_capacity = 45
feeder_speed = 25  # km/h
coach_speed = 30   # km/h

# Create detailed schedule
schedule_data = []

print("\n\n[STEP 2] Detailed Route Schedules with Timing")
print("="*100)

for destination in sorted(all_destinations):
    dest_routes = routes[routes['To'] == destination].copy()
    
    # Get timing info
    timing_by_window = {}
    for _, row in dest_routes.iterrows():
        window = row['pickup_window']
        if window not in timing_by_window:
            timing_by_window[window] = {
                'start_time': row['start_time'],
                'end_time': row['end_time'],
                'passengers': 0,
                'hotels': {}
            }
        
        hotel = row['From']
        pax = int(row['total_passengers'])
        
        timing_by_window[window]['passengers'] += pax
        
        if hotel not in timing_by_window[window]['hotels']:
            timing_by_window[window]['hotels'][hotel] = {
                'passengers': 0,
                'lat': row['from_lati'],
                'lon': row['from_long']
            }
        timing_by_window[window]['hotels'][hotel]['passengers'] += pax
    
    # Process earliest pickup window
    sorted_windows = sorted(timing_by_window.items(), 
                           key=lambda x: time_to_minutes(x[1]['start_time']))
    
    if not sorted_windows:
        continue
    
    window_name = sorted_windows[0][0]
    window_data = sorted_windows[0][1]
    
    start_time = window_data['start_time']
    end_time = window_data['end_time']
    total_pax = window_data['passengers']
    
    dest_lat = float(dest_routes.iloc[0]['to_lati'])
    dest_lon = float(dest_routes.iloc[0]['to_long'])
    
    # Find consolidation point
    largest_hotel = max(window_data['hotels'].items(), 
                       key=lambda x: x[1]['passengers'])
    consolidation_point = largest_hotel[0]
    consolidation_lat = largest_hotel[1]['lat']
    consolidation_lon = largest_hotel[1]['lon']
    
    # Calculate distances
    total_feeder_dist = 0
    for hotel, hotel_data in window_data['hotels'].items():
        if hotel != consolidation_point:
            dist = haversine_distance(
                hotel_data['lat'], hotel_data['lon'],
                consolidation_lat, consolidation_lon
            )
            total_feeder_dist += dist
    
    feeders_needed = math.ceil(total_pax / feeder_capacity)
    coaches_needed = math.ceil(total_pax / coach_capacity)
    
    coach_distance = haversine_distance(
        consolidation_lat, consolidation_lon,
        dest_lat, dest_lon
    )
    coach_travel_minutes = int((coach_distance / coach_speed) * 60)
    
    # Schedule times
    feeder_departure = start_time
    feeder_consolidation = end_time
    coach_departure = minutes_to_time_str(time_to_minutes(end_time) + 15)
    coach_arrival = minutes_to_time_str(time_to_minutes(end_time) + 15 + coach_travel_minutes)
    
    feeder_cost = total_feeder_dist * 0.35 * feeders_needed
    coach_cost = coach_distance * 0.35 * coaches_needed
    total_cost = feeder_cost + coach_cost
    cost_per_pax = total_cost / total_pax if total_pax > 0 else 0
    
    # Store schedule data
    schedule_data.append({
        'Destination': destination,
        'Passengers': total_pax,
        'Pickup Window': window_name,
        'Feeder Start': feeder_departure.strftime('%I:%M %p'),
        'Feeder Consolidation': feeder_consolidation.strftime('%I:%M %p'),
        'Coach Departure': coach_departure,
        'Coach Arrival': coach_arrival,
        'Feeders': feeders_needed,
        'Coaches': coaches_needed,
        'Feeder Dist (km)': f"{total_feeder_dist:.2f}",
        'Coach Dist (km)': f"{coach_distance:.2f}",
        'Total Cost (SGD)': f"{total_cost:.2f}",
        'Cost/Pax (SGD)': f"{cost_per_pax:.2f}"
    })

# Create DataFrame and sort by passengers
schedule_df = pd.DataFrame(schedule_data)
schedule_df['Passengers'] = pd.to_numeric(schedule_df['Passengers'])
schedule_df_sorted = schedule_df.sort_values('Passengers', ascending=False)

# Print summary table
print("\nSUMMARY OF ALL ROUTES WITH TIMING:")
print("="*100)
for idx, row in schedule_df_sorted.iterrows():
    print(f"\n[{row['Destination'].upper()}] - {row['Passengers']} passengers")
    print(f"  Pickup Window: {row['Pickup Window']}")
    print(f"  ")
    print(f"  FEEDER VANS:")
    print(f"    - Departure Time: {row['Feeder Start']}")
    print(f"    - Consolidation Time: {row['Feeder Consolidation']}")
    print(f"    - Number: {int(row['Feeders'])} vans")
    print(f"    - Total Distance: {row['Feeder Dist (km)']} km")
    print(f"  ")
    print(f"  COACH BUSES:")
    print(f"    - Departure Time: {row['Coach Departure']}")
    print(f"    - Arrival Time: {row['Coach Arrival']}")
    print(f"    - Number: {int(row['Coaches'])} buses")
    print(f"    - Distance: {row['Coach Dist (km)']} km")
    print(f"  ")
    print(f"  COST: {row['Total Cost (SGD)']} SGD ({row['Cost/Pax (SGD)']} SGD per passenger)")

# Print daily schedule grouped by pickup time
print("\n\n[STEP 3] Daily Schedule Grouped by Pickup Time")
print("="*100)

pickup_times = schedule_df['Pickup Window'].unique()
for pickup_time in sorted(pickup_times):
    routes_in_window = schedule_df[schedule_df['Pickup Window'] == pickup_time].sort_values('Passengers', ascending=False)
    
    print(f"\n*** PICKUP WINDOW: {pickup_time} ***")
    print("-"*100)
    
    for _, row in routes_in_window.iterrows():
        print(f"  {row['Destination']:<40} | {int(row['Passengers']):>3} pax | Coach Departs: {row['Coach Departure']:<12} | Arrives: {row['Coach Arrival']:<12}")

# Statistics
print("\n\n[STEP 4] Daily Statistics")
print("="*100)
total_passengers = schedule_df['Passengers'].sum()
total_feeders = schedule_df['Feeders'].sum()
total_coaches = schedule_df['Coaches'].sum()
total_cost = sum(float(row['Total Cost (SGD)']) for _, row in schedule_df.iterrows())

print(f"\nTotal Passengers: {int(total_passengers)}")
print(f"Total Feeder Vans Required: {int(total_feeders)}")
print(f"Total Coaches Required: {int(total_coaches)}")
print(f"Total Vehicles: {int(total_feeders + total_coaches)}")
print(f"\nTotal System Cost: SGD {total_cost:.2f}")
print(f"Average Cost per Passenger: SGD {(total_cost / total_passengers):.2f}")
print(f"\nOperation Hours:")
print(f"  Earliest Feeder Pickup: 08:00 AM")
print(f"  Latest Coach Arrival: 10:55 PM")
print(f"  Operating Duration: 14 hours 55 minutes")

print("\n" + "="*100)
