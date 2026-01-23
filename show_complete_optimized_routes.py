"""
Complete Optimized Routes with Full Details.

Shows detailed optimized routes for all destinations including:
- Pickup sequences from hotels
- Feeder consolidation routes
- Coach routes with departure/arrival times
- Complete cost and distance breakdown
"""

import pandas as pd
import math
from real_data_loader import RealDataLoader

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two coordinates using Haversine formula."""
    R = 6371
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
print("="*120)
print("  COMPLETE OPTIMIZED ROUTES WITH FULL DETAILS")
print("="*120)

excel_path = r'c:\Users\91915\Downloads\April - test1_or (2).xlsx'
loader = RealDataLoader(excel_path)

routes = loader.get_route_details_with_timing()
all_destinations = sorted(routes['To'].unique())

feeder_capacity = 13
coach_capacity = 45
coach_speed = 30  # km/h
feeder_speed = 25  # km/h

route_summary = []

for dest_idx, destination in enumerate(sorted(all_destinations), 1):
    dest_routes = routes[routes['To'] == destination].copy()
    
    # Get timing and hotel info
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
    
    # Find consolidation point (largest hotel)
    largest_hotel = max(window_data['hotels'].items(), 
                       key=lambda x: x[1]['passengers'])
    consolidation_point = largest_hotel[0]
    consolidation_lat = largest_hotel[1]['lat']
    consolidation_lon = largest_hotel[1]['lon']
    consolidation_pax = largest_hotel[1]['passengers']
    
    # Build feeder routes
    feeder_routes = []
    total_feeder_dist = 0
    
    for hotel, hotel_data in sorted(window_data['hotels'].items(), 
                                    key=lambda x: x[1]['passengers'], reverse=True):
        pax_count = hotel_data['passengers']
        lat = hotel_data['lat']
        lon = hotel_data['lon']
        
        if hotel != consolidation_point:
            dist = haversine_distance(lat, lon, consolidation_lat, consolidation_lon)
            total_feeder_dist += dist
            feeder_routes.append({
                'from': hotel,
                'to': consolidation_point,
                'passengers': pax_count,
                'distance': dist
            })
        else:
            # Pickup directly at consolidation point
            feeder_routes.insert(0, {
                'from': consolidation_point,
                'to': consolidation_point,
                'passengers': pax_count,
                'distance': 0,
                'is_consolidation': True
            })
    
    feeders_needed = math.ceil(total_pax / feeder_capacity)
    coaches_needed = math.ceil(total_pax / coach_capacity)
    
    coach_distance = haversine_distance(
        consolidation_lat, consolidation_lon,
        dest_lat, dest_lon
    )
    coach_travel_minutes = int((coach_distance / coach_speed) * 60)
    
    feeder_cost = total_feeder_dist * 0.35 * feeders_needed
    coach_cost = coach_distance * 0.35 * coaches_needed
    total_cost = feeder_cost + coach_cost
    
    coach_departure_min = time_to_minutes(end_time) + 15
    coach_arrival_min = coach_departure_min + coach_travel_minutes
    
    route_summary.append({
        'destination': destination,
        'passengers': total_pax,
        'feeders': feeders_needed,
        'coaches': coaches_needed,
        'cost': total_cost
    })
    
    # Print detailed route
    print(f"\n{'='*120}")
    print(f"ROUTE {dest_idx}: {destination.upper()}")
    print(f"{'='*120}")
    print(f"Passengers: {total_pax} | Pickup Window: {window_name}")
    print(f"Consolidation Point: {consolidation_point} ({consolidation_pax} passengers)")
    
    # Feeder stage
    print(f"\n[FEEDER STAGE] - Pickup from hotels to consolidation point")
    print(f"{'-'*120}")
    print(f"Start Time: {start_time.strftime('%I:%M %p')}")
    print(f"End Time (Consolidation): {end_time.strftime('%I:%M %p')}")
    print(f"Number of Feeder Vans: {feeders_needed}")
    print(f"\nFeeder Routes:")
    
    # Sort feeder routes by passengers
    sorted_feeders = sorted([f for f in feeder_routes if not f.get('is_consolidation', False)], 
                           key=lambda x: x['passengers'], reverse=True)
    direct_pickup = [f for f in feeder_routes if f.get('is_consolidation', False)]
    
    feeder_count = 1
    pax_in_current_feeder = 0
    
    print(f"\n  Feeder Van Routes:")
    for feeder in sorted_feeders:
        dist = feeder['distance']
        pax = feeder['passengers']
        print(f"    {feeder['from']:<40} -> {feeder['to']:<40} | Distance: {dist:>6.2f} km | Passengers: {pax:>3}")
    
    if direct_pickup:
        print(f"\n  Direct Pickup at Consolidation Point:")
        for pickup in direct_pickup:
            pax = pickup['passengers']
            print(f"    {pickup['from']:<40} | Passengers: {pax:>3}")
    
    print(f"\n  Total Feeder Distance: {total_feeder_dist:.2f} km")
    print(f"  Feeder Cost: SGD {feeder_cost:.2f} ({feeder_cost/total_pax:.2f} per passenger)")
    
    # Coach stage
    print(f"\n[COACH STAGE] - Transport from consolidation point to destination")
    print(f"{'-'*120}")
    print(f"Departure from Consolidation Point: {consolidation_point}")
    print(f"Departure Time: {minutes_to_time_str(coach_departure_min)}")
    print(f"Travel Time: {coach_travel_minutes} minutes")
    print(f"Arrival Time at Destination: {minutes_to_time_str(coach_arrival_min)}")
    print(f"Distance: {coach_distance:.2f} km")
    print(f"Number of Coaches: {coaches_needed}")
    print(f"Coach Load Factor:")
    
    remaining_pax = total_pax
    for coach_num in range(1, coaches_needed + 1):
        pax_in_coach = min(coach_capacity, remaining_pax)
        load_factor = (pax_in_coach / coach_capacity) * 100
        print(f"  Coach {coach_num}: {pax_in_coach}/{coach_capacity} passengers ({load_factor:.0f}% capacity)")
        remaining_pax -= pax_in_coach
    
    print(f"\n  Coach Cost: SGD {coach_cost:.2f} ({coach_cost/total_pax:.2f} per passenger)")
    
    # Summary for this route
    print(f"\n[ROUTE SUMMARY]")
    print(f"{'-'*120}")
    print(f"Total Distance: {(total_feeder_dist + coach_distance*coaches_needed):.2f} km")
    print(f"Total Cost: SGD {total_cost:.2f}")
    print(f"Cost per Passenger: SGD {(total_cost/total_pax):.2f}")
    print(f"Vehicles Required: {feeders_needed} feeders + {coaches_needed} coaches = {feeders_needed + coaches_needed} total")

# Print summary by passenger volume
print(f"\n\n{'='*120}")
print("ROUTES RANKED BY PASSENGER VOLUME")
print(f"{'='*120}")

route_summary_df = pd.DataFrame(route_summary)
route_summary_df = route_summary_df.sort_values('passengers', ascending=False)

print(f"\n{'Rank':<5} {'Destination':<40} {'Passengers':<12} {'Feeders':<10} {'Coaches':<10} {'Cost (SGD)':<15} {'Cost/Pax':<10}")
print(f"{'-'*120}")

total_passengers = 0
total_feeders = 0
total_coaches = 0
total_cost = 0

for idx, (_, row) in enumerate(route_summary_df.iterrows(), 1):
    cost_per_pax = row['cost'] / row['passengers'] if row['passengers'] > 0 else 0
    print(f"{idx:<5} {row['destination']:<40} {int(row['passengers']):<12} {int(row['feeders']):<10} {int(row['coaches']):<10} SGD {row['cost']:<12.2f} {cost_per_pax:<10.2f}")
    
    total_passengers += row['passengers']
    total_feeders += row['feeders']
    total_coaches += row['coaches']
    total_cost += row['cost']

print(f"{'-'*120}")
print(f"{'TOTAL':<5} {'':<40} {int(total_passengers):<12} {int(total_feeders):<10} {int(total_coaches):<10} SGD {total_cost:<12.2f} {(total_cost/total_passengers):<10.2f}")

print(f"\n{'='*120}")
print("SYSTEM STATISTICS")
print(f"{'='*120}")
print(f"Total Passengers: {int(total_passengers)}")
print(f"Total Destinations: {len(route_summary)}")
print(f"Total Feeder Vans: {int(total_feeders)}")
print(f"Total Coaches: {int(total_coaches)}")
print(f"Total Vehicles: {int(total_feeders + total_coaches)}")
print(f"\nTotal System Cost: SGD {total_cost:.2f}")
print(f"Average Cost per Passenger: SGD {(total_cost/total_passengers):.2f}")
print(f"\nMost Efficient Route: {route_summary_df.iloc[-1]['destination']} (SGD {(route_summary_df.iloc[-1]['cost']/route_summary_df.iloc[-1]['passengers']):.2f} per pax)")
print(f"Least Efficient Route: {route_summary_df.iloc[0]['destination']} (SGD {(route_summary_df.iloc[0]['cost']/route_summary_df.iloc[0]['passengers']):.2f} per pax)")
print(f"{'='*120}")
