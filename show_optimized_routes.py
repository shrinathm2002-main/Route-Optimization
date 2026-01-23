"""
Detailed Route Optimization with Complete Route Mapping.

Shows exact optimized routes for each destination with pickup sequences.
"""

from real_data_loader import load_real_data
import math
from datetime import datetime, timedelta

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate distance in km between two coordinates."""
    R = 6371
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    return R * c

def estimate_time(distance_km):
    """Estimate travel time in minutes (3 min per km in city)."""
    return distance_km * 3

print("\n" + "="*120)
print("  SINGAPORE ROUTE OPTIMIZER - DETAILED ROUTE MAPPING")
print("="*120)
print(f"\nDate: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

loader = load_real_data()
routes = loader.get_route_details()

feeder_capacity = 13
coach_capacity = 45
feeder_cost_per_km = 0.35
coach_cost_per_km = 0.35

dest_summary = routes.groupby('To')['total_passengers'].sum().sort_values(ascending=False).head(5)

for dest_idx, (destination, pax_total) in enumerate(dest_summary.items(), 1):
    dest_data = routes[routes['To'] == destination].copy()
    
    pickup_agg = dest_data.groupby('From').agg({
        'total_passengers': 'sum',
        'from_lati': 'first',
        'from_long': 'first'
    }).reset_index()
    
    pickup_agg = pickup_agg.sort_values('total_passengers', ascending=False)
    
    final_pickup = pickup_agg.iloc[0]
    final_pickup_name = final_pickup['From']
    final_pickup_lat = final_pickup['from_lati']
    final_pickup_long = final_pickup['from_long']
    final_pickup_pax = int(final_pickup['total_passengers'])
    
    dest_row = dest_data.iloc[0]
    dest_lat = dest_row['to_lati']
    dest_long = dest_row['to_long']
    
    print("="*120)
    print(f"DESTINATION {dest_idx}: {destination.upper()}")
    print("="*120)
    
    print(f"\n[OVERVIEW]")
    print(f"  Total passengers: {int(pax_total)}")
    print(f"  Pickup locations: {len(pickup_agg)}")
    print(f"  Final consolidation point: {final_pickup_name}")
    
    # STAGE 1: FEEDER ROUTES
    print(f"\n{'─'*120}")
    print(f"STAGE 1: FEEDER VAN ROUTES (Consolidation to {final_pickup_name})")
    print(f"{'─'*120}\n")
    
    feeder_routes = []
    feeder_id = 1
    consolidation_pax = 0
    
    for i, row in pickup_agg[pickup_agg['From'] != final_pickup_name].iterrows():
        hotel_name = row['From']
        hotel_pax = int(row['total_passengers'])
        hotel_lat = row['from_lati']
        hotel_long = row['from_long']
        
        distance = haversine_distance(hotel_lat, hotel_long, final_pickup_lat, final_pickup_long)
        time = estimate_time(distance)
        cost = distance * feeder_cost_per_km
        
        feeder_routes.append({
            'id': feeder_id,
            'from': hotel_name,
            'to': final_pickup_name,
            'passengers': hotel_pax,
            'distance': distance,
            'time': time,
            'cost': cost
        })
        
        consolidation_pax += hotel_pax
        
        print(f"[FEEDER_{feeder_id}]")
        print(f"   Pickup:      {hotel_name}")
        print(f"   Dropoff:     {final_pickup_name}")
        print(f"   Passengers:  {hotel_pax} pax")
        print(f"   Distance:    {distance:.2f} km")
        print(f"   Time:        {time:.1f} minutes")
        print(f"   Cost:        SGD {cost:.2f}")
        print(f"   Route:       ({hotel_lat:.6f}, {hotel_long:.6f}) → ({final_pickup_lat:.6f}, {final_pickup_long:.6f})")
        print()
        
        feeder_id += 1
    
    total_feeder_cost = sum(f['cost'] for f in feeder_routes)
    num_feeders = (consolidation_pax + feeder_capacity - 1) // feeder_capacity if consolidation_pax > 0 else 0
    
    print(f"{'─'*120}")
    print(f"FEEDER SUMMARY:")
    print(f"  Total consolidation routes: {len(feeder_routes)}")
    print(f"  Passengers to consolidate: {consolidation_pax}")
    print(f"  Feeders needed: {num_feeders}")
    print(f"  Total distance: {sum(f['distance'] for f in feeder_routes):.2f} km")
    print(f"  Total feeder cost: SGD {total_feeder_cost:.2f}")
    
    # STAGE 2: COACH ROUTES
    print(f"\n{'─'*120}")
    print(f"STAGE 2: COACH BUS ROUTES ({final_pickup_name} → {destination})")
    print(f"{'─'*120}\n")
    
    coach_distance = haversine_distance(
        final_pickup_lat, final_pickup_long,
        dest_lat, dest_long
    )
    coach_time = estimate_time(coach_distance)
    
    total_pax = int(pax_total)
    coaches_needed = (total_pax + coach_capacity - 1) // coach_capacity
    
    coach_routes = []
    remaining_pax = total_pax
    coach_id = 1
    
    # Include final pickup hotel passengers
    passengers_at_final = final_pickup_pax + consolidation_pax
    
    while remaining_pax > 0:
        pax_in_coach = min(remaining_pax, coach_capacity)
        load_factor = (pax_in_coach / coach_capacity) * 100
        cost = coach_distance * coach_cost_per_km
        
        coach_routes.append({
            'id': coach_id,
            'from': final_pickup_name,
            'to': destination,
            'passengers': pax_in_coach,
            'distance': coach_distance,
            'time': coach_time,
            'cost': cost,
            'load_factor': load_factor
        })
        
        print(f"[COACH_{coach_id}]")
        print(f"   Pickup:      {final_pickup_name} (Consolidation Point)")
        print(f"   Destination: {destination}")
        print(f"   Passengers:  {pax_in_coach}/{coach_capacity} ({load_factor:.1f}% load)")
        print(f"   Distance:    {coach_distance:.2f} km")
        print(f"   Time:        {coach_time:.1f} minutes")
        print(f"   Cost:        SGD {cost:.2f}")
        print(f"   Route:       ({final_pickup_lat:.6f}, {final_pickup_long:.6f}) → ({dest_lat:.6f}, {dest_long:.6f})")
        print()
        
        remaining_pax -= pax_in_coach
        coach_id += 1
    
    total_coach_cost = sum(c['cost'] for c in coach_routes)
    
    print(f"{'─'*120}")
    print(f"COACH SUMMARY:")
    print(f"  Total coaches needed: {len(coach_routes)}")
    print(f"  Total distance: {sum(c['distance'] for c in coach_routes):.2f} km")
    print(f"  Total coach cost: SGD {total_coach_cost:.2f}")
    
    # STAGE 3: DETAILED PICKUP SEQUENCE
    print(f"\n{'─'*120}")
    print(f"STAGE 3: COMPLETE PICKUP SEQUENCE")
    print(f"{'─'*120}\n")
    
    print(f"PICKUP HOTELS SORTED BY CONSOLIDATION PRIORITY:\n")
    
    for i, row in pickup_agg.iterrows():
        hotel = row['From']
        pax = int(row['total_passengers'])
        if hotel == final_pickup_name:
            print(f"{i+1}. {hotel:<50} {pax:>3} pax (FINAL PICKUP POINT)")
        else:
            print(f"{i+1}. {hotel:<50} {pax:>3} pax (→ consolidate to {final_pickup_name})")
    
    # STAGE 4: TIMELINE
    print(f"\n{'─'*120}")
    print(f"STAGE 4: DEPARTURE TIMELINE")
    print(f"{'─'*120}\n")
    
    # Assume all feeders start at 8:00 AM
    start_time = datetime.strptime("08:00", "%H:%M")
    
    print(f"FEEDER DEPARTURE TIMES (from respective hotels):")
    for i, route in enumerate(feeder_routes, 1):
        print(f"  Feeder_{i}: {start_time.strftime('%H:%M')} - {route['from']}")
    
    max_feeder_time = max(f['time'] for f in feeder_routes) if feeder_routes else 0
    consolidation_time = start_time + timedelta(minutes=max_feeder_time)
    
    print(f"\nCONSOLIDATION AT {final_pickup_name}:")
    print(f"  All feeders arrive by: {consolidation_time.strftime('%H:%M')} ({max_feeder_time:.1f} min)")
    
    # Coaches depart 15 min after consolidation
    coach_departure = consolidation_time + timedelta(minutes=15)
    coach_arrival = coach_departure + timedelta(minutes=coach_time)
    
    print(f"\nCOACH DEPARTURE:")
    print(f"  Departure time from {final_pickup_name}: {coach_departure.strftime('%H:%M')}")
    print(f"  Arrival time at {destination}: {coach_arrival.strftime('%H:%M')} ({coach_time:.1f} min)")
    
    # STAGE 5: COST SUMMARY
    print(f"\n{'─'*120}")
    print(f"STAGE 5: COST ANALYSIS")
    print(f"{'─'*120}\n")
    
    total_cost = total_feeder_cost + total_coach_cost
    cost_per_pax = total_cost / total_pax
    
    print(f"Cost Breakdown:")
    print(f"  Feeder cost:       SGD {total_feeder_cost:>8.2f} ({num_feeders} vehicles)")
    print(f"  Coach cost:        SGD {total_coach_cost:>8.2f} ({len(coach_routes)} vehicles)")
    print(f"  {'─'*40}")
    print(f"  TOTAL COST:        SGD {total_cost:>8.2f}")
    print(f"\nPassenger Metrics:")
    print(f"  Total passengers:  {total_pax}")
    print(f"  Cost per pax:      SGD {cost_per_pax:>8.2f}")
    print(f"  Total distance:    {sum(f['distance'] for f in feeder_routes) + sum(c['distance'] for c in coach_routes):.2f} km")
    
    # STAGE 6: VEHICLE ALLOCATION MAP
    print(f"\n{'─'*120}")
    print(f"STAGE 6: VEHICLE ALLOCATION MAP")
    print(f"{'─'*120}\n")
    
    print(f"VEHICLES DEPLOYED:")
    for route in feeder_routes:
        print(f"  [FEEDER] {route['from']:<50} -> {route['to']:<30} ({route['passengers']} pax)")
    
    for route in coach_routes:
        print(f"  [COACH] {route['from']:<50} -> {route['to']:<30} ({route['passengers']}/{coach_capacity} pax)")
    
    print("\n")

# FINAL SUMMARY
print("\n" + "="*120)
print("  COMPLETE OPTIMIZATION SUMMARY")
print("="*120)

all_results = []

for destination in dest_summary.index:
    dest_data = routes[routes['To'] == destination].copy()
    pickup_agg = dest_data.groupby('From').agg({
        'total_passengers': 'sum',
        'from_lati': 'first',
        'from_long': 'first'
    }).reset_index()
    
    pickup_agg = pickup_agg.sort_values('total_passengers', ascending=False)
    
    final_pickup = pickup_agg.iloc[0]
    final_pickup_lat = final_pickup['from_lati']
    final_pickup_long = final_pickup['from_long']
    
    dest_row = dest_data.iloc[0]
    dest_lat = dest_row['to_lati']
    dest_long = dest_row['to_long']
    
    pax_total = int(dest_summary[destination])
    
    feeder_cost = 0
    for _, row in pickup_agg[pickup_agg['From'] != final_pickup['From']].iterrows():
        distance = haversine_distance(row['from_lati'], row['from_long'], final_pickup_lat, final_pickup_long)
        feeder_cost += distance * feeder_cost_per_km
    
    coach_distance = haversine_distance(final_pickup_lat, final_pickup_long, dest_lat, dest_long)
    coaches = (pax_total + coach_capacity - 1) // coach_capacity
    coach_cost = coach_distance * coach_cost_per_km * coaches
    
    total = feeder_cost + coach_cost
    
    all_results.append({
        'dest': destination,
        'pax': pax_total,
        'cost': total
    })

print(f"\n{'Destination':<40} {'Passengers':>12} {'Total Cost':>15} {'Per Passenger':>15}")
print(f"{'─'*40} {'─'*12} {'─'*15} {'─'*15}")

total_pax_all = 0
total_cost_all = 0

for result in all_results:
    dest = result['dest'][:40]
    pax = result['pax']
    cost = result['cost']
    per_pax = cost / pax if pax > 0 else 0
    
    print(f"{dest:<40} {pax:>12} SGD {cost:>13.2f} SGD {per_pax:>13.2f}")
    
    total_pax_all += pax
    total_cost_all += cost

print(f"{'─'*40} {'─'*12} {'─'*15} {'─'*15}")
print(f"{'TOTAL (Top 5)':<40} {total_pax_all:>12} SGD {total_cost_all:>13.2f} SGD {total_cost_all/total_pax_all:>13.2f}")

print("\n" + "="*120)
print("[OK] ROUTE OPTIMIZATION COMPLETE")
print("="*120 + "\n")
