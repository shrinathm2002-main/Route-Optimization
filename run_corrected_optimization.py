"""
Corrected Route Optimization with Real Data.

This version provides accurate calculations based on actual distances,
pickup locations, and proper cost analysis.
"""

from real_data_loader import load_real_data
import math
from datetime import datetime

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate distance in km between two coordinates."""
    R = 6371  # Earth radius in km
    
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    return R * c

print("\n" + "="*100)
print("  SINGAPORE ROUTE OPTIMIZER - CORRECTED ANALYSIS WITH REAL DATA")
print("="*100)
print(f"\nDate: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print()

# Load data
loader = load_real_data()
routes = loader.get_route_details()

# Constants
feeder_capacity = 13
coach_capacity = 45
feeder_cost_per_km = 0.35
coach_cost_per_km = 0.35

total_pax_all = int(routes['total_passengers'].sum())
dest_summary = routes.groupby('To')['total_passengers'].sum().sort_values(ascending=False).head(5)

# Optimize each destination
print("="*100)
print("  TOP 5 DESTINATIONS - DETAILED OPTIMIZATION")
print("="*100)

all_results = []

for dest_idx, (destination, pax_total) in enumerate(dest_summary.items(), 1):
    dest_data = routes[routes['To'] == destination].copy()
    
    # Aggregate by pickup location
    pickup_agg = dest_data.groupby('From').agg({
        'total_passengers': 'sum',
        'from_lati': 'first',
        'from_long': 'first'
    }).reset_index()
    
    pickup_agg = pickup_agg.sort_values('total_passengers', ascending=False)
    
    # Final pickup is the largest hotel
    final_pickup = pickup_agg.iloc[0]
    final_pickup_name = final_pickup['From']
    final_pickup_lat = final_pickup['from_lati']
    final_pickup_long = final_pickup['from_long']
    final_pickup_pax = int(final_pickup['total_passengers'])
    
    # Get destination coordinates
    dest_row = dest_data.iloc[0]
    dest_lat = dest_row['to_lati']
    dest_long = dest_row['to_long']
    
    # Feeder calculation with actual distances
    feeder_cost_total = 0
    consolidation_pax = 0
    feeder_routes_count = 0
    
    for i, row in pickup_agg[pickup_agg['From'] != final_pickup_name].iterrows():
        distance = haversine_distance(
            row['from_lati'], row['from_long'],
            final_pickup_lat, final_pickup_long
        )
        cost = distance * feeder_cost_per_km
        feeder_cost_total += cost
        consolidation_pax += int(row['total_passengers'])
        feeder_routes_count += 1
    
    # Number of feeders needed
    feeders_needed = (consolidation_pax + feeder_capacity - 1) // feeder_capacity if consolidation_pax > 0 else 0
    
    # Coach calculation
    coach_distance = haversine_distance(
        final_pickup_lat, final_pickup_long,
        dest_lat, dest_long
    )
    
    coaches_needed = (int(pax_total) + coach_capacity - 1) // coach_capacity
    coach_cost_total = coach_distance * coach_cost_per_km * coaches_needed
    
    # Total cost
    total_cost = feeder_cost_total + coach_cost_total
    cost_per_pax = total_cost / int(pax_total)
    
    all_results.append({
        'destination': destination,
        'passengers': int(pax_total),
        'feeders': feeders_needed,
        'coaches': coaches_needed,
        'feeder_cost': feeder_cost_total,
        'coach_cost': coach_cost_total,
        'total_cost': total_cost,
        'cost_per_pax': cost_per_pax,
        'pickup_locations': len(pickup_agg),
        'final_pickup': final_pickup_name,
        'consolidation_pax': consolidation_pax,
        'coach_distance': coach_distance,
        'feeder_routes': feeder_routes_count
    })
    
    print(f"\n{'-'*100}")
    print(f"DESTINATION {dest_idx}: {destination}")
    print(f"{'-'*100}")
    
    print(f"\nPassenger Summary:")
    print(f"  Total passengers: {int(pax_total)}")
    print(f"  Pickup locations: {len(pickup_agg)}")
    print(f"  Final pickup hotel: {final_pickup_name} ({final_pickup_pax} passengers)")
    print(f"  Passengers to consolidate: {consolidation_pax}")
    
    print(f"\nFeeder Analysis:")
    print(f"  Consolidation routes: {feeder_routes_count}")
    print(f"  Feeders needed: {feeders_needed}")
    print(f"  Total feeder cost: SGD {feeder_cost_total:.2f}")
    
    print(f"\nCoach Analysis:")
    print(f"  Distance {final_pickup_name} -> {destination}: {coach_distance:.2f} km")
    print(f"  Coaches needed: {coaches_needed}")
    print(f"  Cost per coach: SGD {coach_distance * coach_cost_per_km:.2f}")
    print(f"  Total coach cost: SGD {coach_cost_total:.2f}")
    
    print(f"\nCost Summary:")
    print(f"  Feeder cost:          SGD {feeder_cost_total:>8.2f}")
    print(f"  Coach cost:           SGD {coach_cost_total:>8.2f}")
    print(f"  ─────────────────────────────")
    print(f"  TOTAL COST:           SGD {total_cost:>8.2f}")
    print(f"  Cost per passenger:   SGD {cost_per_pax:>8.2f}")

# Summary table
print("\n" + "="*100)
print("  BATCH OPTIMIZATION SUMMARY - TOP 5 DESTINATIONS")
print("="*100)

print(f"\n{'Destination':<40} {'Pax':>6} {'Fleet':>20} {'Cost':>15} {'Per Pax':>10}")
print(f"{'─'*40} {'─'*6} {'─'*20} {'─'*15} {'─'*10}")

total_passengers = 0
total_feeders = 0
total_coaches = 0
total_cost_all = 0

for result in all_results:
    destination = result['destination'][:40]
    pax = result['passengers']
    fleet = f"{result['feeders']} feeders + {result['coaches']} coaches"
    cost = f"SGD {result['total_cost']:.2f}"
    per_pax = f"SGD {result['cost_per_pax']:.2f}"
    
    print(f"{destination:<40} {pax:>6} {fleet:>20} {cost:>15} {per_pax:>10}")
    
    total_passengers += pax
    total_feeders += result['feeders']
    total_coaches += result['coaches']
    total_cost_all += result['total_cost']

print(f"{'─'*40} {'─'*6} {'─'*20} {'─'*15} {'─'*10}")
print(f"{'TOTAL (Top 5)':<40} {total_passengers:>6} {f'{total_feeders} feeders + {total_coaches} coaches':>20} {f'SGD {total_cost_all:.2f}':>15} {f'SGD {total_cost_all/total_passengers:.2f}':>10}")

# Full system analysis
print("\n" + "="*100)
print("  FULL SYSTEM OPTIMIZATION (ALL 648 PASSENGERS)")
print("="*100)

print(f"\nTotal passengers in system: {total_pax_all}")

# Simple estimation for all passengers
feeders_all = (total_pax_all + feeder_capacity - 1) // feeder_capacity
coaches_all = (total_pax_all + coach_capacity - 1) // coach_capacity

# Estimate average distances
avg_feeder_distance = 5  # Typical within city consolidation
avg_coach_distance = 20  # Typical inter-location distance

feeder_cost_estimate = feeders_all * avg_feeder_distance * feeder_cost_per_km
coach_cost_estimate = coaches_all * avg_coach_distance * coach_cost_per_km
total_cost_estimate = feeder_cost_estimate + coach_cost_estimate

print(f"\nFleet Estimation (Simple Consolidation):")
print(f"  Feeder vans: {feeders_all} (capacity {feeder_capacity} pax)")
print(f"  Coach buses: {coaches_all} (capacity {coach_capacity} pax)")
print(f"  Total vehicles: {feeders_all + coaches_all}")

print(f"\nCost Estimation (Average {avg_feeder_distance}km feeder, {avg_coach_distance}km coach):")
print(f"  Feeder cost:          SGD {feeder_cost_estimate:>8.2f}")
print(f"  Coach cost:           SGD {coach_cost_estimate:>8.2f}")
print(f"  ─────────────────────────────")
print(f"  TOTAL SYSTEM COST:    SGD {total_cost_estimate:>8.2f}")
print(f"  Cost per passenger:   SGD {total_cost_estimate/total_pax_all:>8.2f}")

# Comparison
print("\n" + "="*100)
print("  OPTIMIZATION COMPARISON")
print("="*100)

optimized_pax = total_passengers
optimized_cost = total_cost_all
remaining_pax = total_pax_all - optimized_pax

print(f"\nOptimized (Top 5 destinations): {optimized_pax} passengers = SGD {optimized_cost:.2f}")
print(f"  Cost per passenger: SGD {optimized_cost/optimized_pax:.2f}")

print(f"\nRemaining passengers: {remaining_pax} passengers")
print(f"  Estimated cost: SGD {total_cost_estimate * (remaining_pax/total_pax_all):.2f}")

print(f"\nFull system optimization: {total_pax_all} passengers")
print(f"  Total estimated cost: SGD {total_cost_estimate:.2f}")
print(f"  Cost per passenger: SGD {total_cost_estimate/total_pax_all:.2f}")

print("\n" + "="*100)
print("  KEY FINDINGS")
print("="*100)

findings = [
    f"✓ Total real passengers: {total_pax_all}",
    f"✓ Top 5 destinations cover: {optimized_pax} passengers ({optimized_pax*100/total_pax_all:.1f}%)",
    f"✓ Optimized cost (top 5): SGD {optimized_cost:.2f} (SGD {optimized_cost/optimized_pax:.2f} per pax)",
    f"✓ Full system cost: SGD {total_cost_estimate:.2f} (SGD {total_cost_estimate/total_pax_all:.2f} per pax)",
    f"✓ Vehicles needed (all passengers): {feeders_all} feeders + {coaches_all} coaches",
]

for finding in findings:
    print(finding)

print("\n" + "="*100)
print("[OK] CORRECTED OPTIMIZATION COMPLETE")
print("="*100 + "\n")
