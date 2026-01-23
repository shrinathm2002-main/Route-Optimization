"""
Complete Route Optimization for All 648 Passengers.

Optimizes routes for all destinations and all passengers in the dataset.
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
print("  COMPLETE ROUTE OPTIMIZATION - ALL 648 PASSENGERS")
print("="*120)
print(f"\nDate: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

loader = load_real_data()
routes = loader.get_route_details()

feeder_capacity = 13
coach_capacity = 45
feeder_cost_per_km = 0.35
coach_cost_per_km = 0.35

# Get all destinations
all_destinations = routes['To'].unique()
print(f"Processing {len(all_destinations)} destinations with {len(routes)} total bookings...\n")

all_results = []
grand_total_cost = 0
grand_total_pax = 0
grand_total_feeders = 0
grand_total_coaches = 0

for dest_idx, destination in enumerate(sorted(all_destinations), 1):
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
    
    pax_total = int(dest_data['total_passengers'].sum())
    
    print("="*120)
    print(f"[{dest_idx}/{len(all_destinations)}] DESTINATION: {destination.upper()}")
    print("="*120)
    
    print(f"\n[OVERVIEW]")
    print(f"  Total passengers: {pax_total}")
    print(f"  Pickup locations: {len(pickup_agg)}")
    print(f"  Final consolidation point: {final_pickup_name} ({final_pickup_pax} pax)")
    
    # Calculate feeder cost and routes
    feeder_cost = 0
    consolidation_pax = 0
    feeder_routes = []
    
    for i, row in pickup_agg[pickup_agg['From'] != final_pickup_name].iterrows():
        distance = haversine_distance(
            row['from_lati'], row['from_long'],
            final_pickup_lat, final_pickup_long
        )
        cost = distance * feeder_cost_per_km
        feeder_cost += cost
        consolidation_pax += int(row['total_passengers'])
        
        feeder_routes.append({
            'from': row['From'],
            'to': final_pickup_name,
            'pax': int(row['total_passengers']),
            'distance': distance,
            'cost': cost
        })
    
    feeders_needed = (consolidation_pax + feeder_capacity - 1) // feeder_capacity if consolidation_pax > 0 else 0
    
    # Calculate coach routes
    coach_distance = haversine_distance(
        final_pickup_lat, final_pickup_long,
        dest_lat, dest_long
    )
    
    coaches_needed = (pax_total + coach_capacity - 1) // coach_capacity
    coach_cost = coach_distance * coach_cost_per_km * coaches_needed
    
    total_cost = feeder_cost + coach_cost
    
    print(f"\n[FEEDER ROUTES]")
    if feeder_routes:
        for route in feeder_routes:
            print(f"  {route['from']:<50} -> {route['to']:<30} {route['pax']:3} pax | {route['distance']:6.2f} km | SGD {route['cost']:6.2f}")
        print(f"  Total: {feeders_needed} feeders, {consolidation_pax} pax, SGD {feeder_cost:.2f}")
    else:
        print(f"  No consolidation needed (single pickup location)")
    
    print(f"\n[COACH ROUTES]")
    remaining_pax = pax_total
    coach_id = 1
    for i in range(coaches_needed):
        pax_in_coach = min(remaining_pax, coach_capacity)
        load = (pax_in_coach / coach_capacity) * 100
        print(f"  Coach_{coach_id}: {final_pickup_name} -> {destination} | {pax_in_coach}/{coach_capacity} pax ({load:.1f}%) | {coach_distance:.2f} km | SGD {coach_distance * coach_cost_per_km:.2f}")
        coach_id += 1
        remaining_pax -= pax_in_coach
    
    print(f"  Total: {coaches_needed} coaches, SGD {coach_cost:.2f}")
    
    print(f"\n[COST SUMMARY]")
    print(f"  Feeder cost:      SGD {feeder_cost:>8.2f}")
    print(f"  Coach cost:       SGD {coach_cost:>8.2f}")
    print(f"  TOTAL:            SGD {total_cost:>8.2f}")
    print(f"  Per passenger:    SGD {total_cost/pax_total:>8.2f}")
    
    all_results.append({
        'destination': destination,
        'passengers': pax_total,
        'feeders': feeders_needed,
        'coaches': coaches_needed,
        'cost': total_cost,
        'cost_per_pax': total_cost / pax_total
    })
    
    grand_total_cost += total_cost
    grand_total_pax += pax_total
    grand_total_feeders += feeders_needed
    grand_total_coaches += coaches_needed

# Final comprehensive summary
print("\n" + "="*120)
print("  COMPLETE OPTIMIZATION SUMMARY - ALL 648 PASSENGERS")
print("="*120)

print(f"\n{'Destination':<50} {'Pax':>8} {'Feeders':>10} {'Coaches':>10} {'Cost':>15} {'Per Pax':>12}")
print(f"{'─'*50} {'─'*8} {'─'*10} {'─'*10} {'─'*15} {'─'*12}")

for result in sorted(all_results, key=lambda x: x['passengers'], reverse=True):
    dest = result['destination'][:50]
    pax = result['passengers']
    feeders = result['feeders']
    coaches = result['coaches']
    cost = result['cost']
    per_pax = result['cost_per_pax']
    
    print(f"{dest:<50} {pax:>8} {feeders:>10} {coaches:>10} SGD {cost:>13.2f} SGD {per_pax:>10.2f}")

print(f"{'─'*50} {'─'*8} {'─'*10} {'─'*10} {'─'*15} {'─'*12}")
print(f"{'TOTAL':<50} {grand_total_pax:>8} {grand_total_feeders:>10} {grand_total_coaches:>10} SGD {grand_total_cost:>13.2f} SGD {grand_total_cost/grand_total_pax:>10.2f}")

# Statistics
print("\n" + "="*120)
print("  OPTIMIZATION STATISTICS")
print("="*120)

print(f"\nPassenger Distribution:")
print(f"  Total passengers: {grand_total_pax}")
print(f"  Total destinations: {len(all_results)}")
print(f"  Average passengers per destination: {grand_total_pax/len(all_results):.1f}")
print(f"  Min passengers per destination: {min(r['passengers'] for r in all_results)}")
print(f"  Max passengers per destination: {max(r['passengers'] for r in all_results)}")

print(f"\nVehicle Requirements:")
print(f"  Total feeders needed: {grand_total_feeders}")
print(f"  Total coaches needed: {grand_total_coaches}")
print(f"  Total vehicles: {grand_total_feeders + grand_total_coaches}")

print(f"\nCost Analysis:")
print(f"  Total system cost: SGD {grand_total_cost:.2f}")
print(f"  Average cost per passenger: SGD {grand_total_cost/grand_total_pax:.2f}")
print(f"  Min cost per passenger: SGD {min(r['cost_per_pax'] for r in all_results):.2f}")
print(f"  Max cost per passenger: SGD {max(r['cost_per_pax'] for r in all_results):.2f}")

# Top 10 by passengers
print(f"\n" + "="*120)
print("  TOP 10 DESTINATIONS BY PASSENGER COUNT")
print("="*120)

top_10 = sorted(all_results, key=lambda x: x['passengers'], reverse=True)[:10]

for i, result in enumerate(top_10, 1):
    dest = result['destination']
    pax = result['passengers']
    pct = (pax / grand_total_pax) * 100
    cost = result['cost']
    
    print(f"{i:2}. {dest:<50} {pax:>4} pax ({pct:>5.1f}%) | SGD {cost:>8.2f}")

print("\n" + "="*120)
print("[OK] COMPLETE ROUTE OPTIMIZATION FOR ALL 648 PASSENGERS FINISHED")
print("="*120 + "\n")
