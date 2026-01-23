"""
Diagnostic script to verify optimization calculations.

Checks if the optimization output is correct based on actual data.
"""

from real_data_loader import load_real_data
import math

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
print("  OPTIMIZATION VERIFICATION & DIAGNOSTIC REPORT")
print("="*100)

# Load data
loader = load_real_data()

print("\n" + "-"*100)
print("SECTION 1: DATA VALIDATION")
print("-"*100)

routes = loader.get_route_details()

# Check total passengers
total_pax = int(routes['total_passengers'].sum())
print(f"\n✓ Total passengers in data: {total_pax}")

# Check top 5 destinations
dest_summary = routes.groupby('To')['total_passengers'].sum().sort_values(ascending=False).head(5)
print(f"\n✓ Top 5 destinations:")
for i, (dest, pax) in enumerate(dest_summary.items(), 1):
    print(f"  {i}. {dest:<50} {int(pax):3} passengers")

print(f"\n✓ Total in top 5: {int(dest_summary.sum())} passengers")

# Verify individual destination calculations
print("\n" + "-"*100)
print("SECTION 2: PER-DESTINATION DETAILED CALCULATIONS")
print("-"*100)

feeder_capacity = 13
coach_capacity = 45
feeder_cost_per_km = 0.35
coach_cost_per_km = 0.35

for dest_idx, (destination, pax_total) in enumerate(dest_summary.items(), 1):
    print(f"\n{'='*100}")
    print(f"DESTINATION {dest_idx}: {destination} ({int(pax_total)} passengers)")
    print(f"{'='*100}")
    
    # Get all trips to this destination
    dest_data = routes[routes['To'] == destination].copy()
    
    print(f"\nTotal trips to destination: {len(dest_data)}")
    
    # Aggregate by pickup location
    pickup_agg = dest_data.groupby('From').agg({
        'total_passengers': 'sum',
        'from_lati': 'first',
        'from_long': 'first'
    }).reset_index()
    
    pickup_agg = pickup_agg.sort_values('total_passengers', ascending=False)
    
    print(f"Pickup locations: {len(pickup_agg)}")
    print(f"\nPickup breakdown:")
    for i, row in pickup_agg.iterrows():
        pct = (row['total_passengers'] / pax_total) * 100
        print(f"  {row['From']:<50} {int(row['total_passengers']):3} pax ({pct:5.1f}%)")
    
    # Final pickup is the largest
    final_pickup = pickup_agg.iloc[0]
    final_pickup_name = final_pickup['From']
    final_pickup_lat = final_pickup['from_lati']
    final_pickup_long = final_pickup['from_long']
    final_pickup_pax = int(final_pickup['total_passengers'])
    
    print(f"\nFinal Pickup Hotel: {final_pickup_name}")
    print(f"Passengers at final pickup: {final_pickup_pax}")
    
    # Get destination coordinates
    dest_row = dest_data.iloc[0]
    dest_lat = dest_row['to_lati']
    dest_long = dest_row['to_long']
    
    print(f"\nDestination Coordinates: ({dest_lat:.6f}, {dest_long:.6f})")
    print(f"Final Pickup Coordinates: ({final_pickup_lat:.6f}, {final_pickup_long:.6f})")
    
    # Calculate actual feeder routes and costs
    print(f"\n--- FEEDER ANALYSIS ---")
    
    feeder_routes = pickup_agg[pickup_agg['From'] != final_pickup_name].copy()
    remaining_pax = int(pax_total - final_pickup_pax)
    
    print(f"Hotels to consolidate (excluding final pickup): {len(feeder_routes)}")
    print(f"Passengers to consolidate: {remaining_pax}")
    
    total_feeder_distance = 0
    total_feeder_cost = 0
    
    for i, row in feeder_routes.iterrows():
        distance = haversine_distance(
            row['from_lati'], row['from_long'],
            final_pickup_lat, final_pickup_long
        )
        cost = distance * feeder_cost_per_km
        total_feeder_distance += distance
        total_feeder_cost += cost
        
        print(f"  {row['From']:<50} {int(row['total_passengers']):2} pax | {distance:6.2f} km | SGD {cost:6.2f}")
    
    # Calculate coach routes
    print(f"\n--- COACH ANALYSIS ---")
    
    coach_distance = haversine_distance(
        final_pickup_lat, final_pickup_long,
        dest_lat, dest_long
    )
    
    print(f"Distance from {final_pickup_name} to {destination}: {coach_distance:.2f} km")
    
    # Number of coaches needed
    num_coaches = (int(pax_total) + coach_capacity - 1) // coach_capacity
    
    print(f"Total passengers: {int(pax_total)}")
    print(f"Coach capacity: {coach_capacity}")
    print(f"Coaches needed: {num_coaches}")
    
    # Cost per coach
    coach_cost_per_vehicle = coach_distance * coach_cost_per_km
    total_coach_cost = coach_cost_per_vehicle * num_coaches
    
    print(f"Cost per coach: SGD {coach_cost_per_vehicle:.2f}")
    print(f"Total coach cost: SGD {total_coach_cost:.2f}")
    
    # Total cost
    total_cost = total_feeder_cost + total_coach_cost
    cost_per_pax = total_cost / int(pax_total)
    
    print(f"\n--- COST SUMMARY ---")
    print(f"Total feeder cost: SGD {total_feeder_cost:.2f}")
    print(f"Total coach cost: SGD {total_coach_cost:.2f}")
    print(f"TOTAL COST: SGD {total_cost:.2f}")
    print(f"Cost per passenger: SGD {cost_per_pax:.2f}")
    
    # Fleet summary
    num_feeders = (remaining_pax + feeder_capacity - 1) // feeder_capacity if remaining_pax > 0 else 0
    
    print(f"\n--- FLEET SUMMARY ---")
    print(f"Feeders needed: {num_feeders}")
    print(f"Coaches needed: {num_coaches}")
    print(f"Total vehicles: {num_feeders + num_coaches}")

# Full system analysis
print("\n" + "="*100)
print("SECTION 3: FULL SYSTEM ANALYSIS (ALL 648 PASSENGERS)")
print("="*100)

print(f"\nTotal passengers: {total_pax}")
print(f"Feeder capacity: {feeder_capacity} pax")
print(f"Coach capacity: {coach_capacity} pax")

# If consolidated at central point
feeders_for_all = (total_pax + feeder_capacity - 1) // feeder_capacity
coaches_for_all = (total_pax + coach_capacity - 1) // coach_capacity

print(f"\nSimple consolidation (all passengers):")
print(f"  Feeders needed: {feeders_for_all}")
print(f"  Coaches needed: {coaches_for_all}")

# Estimate average distances
avg_feeder_km = 5  # Typical within city
avg_coach_km = 20  # Longer distances

feeder_cost_all = feeders_for_all * avg_feeder_km * feeder_cost_per_km
coach_cost_all = coaches_for_all * avg_coach_km * coach_cost_per_km
total_cost_all = feeder_cost_all + coach_cost_all

print(f"\nEstimated costs (assuming {avg_feeder_km}km feeder, {avg_coach_km}km coach):")
print(f"  Feeder cost: SGD {feeder_cost_all:.2f}")
print(f"  Coach cost: SGD {coach_cost_all:.2f}")
print(f"  TOTAL: SGD {total_cost_all:.2f}")
print(f"  Cost per passenger: SGD {total_cost_all/total_pax:.2f}")

print("\n" + "="*100)
print("VERIFICATION CHECKLIST")
print("="*100)

checks = [
    ("✓", "Total passengers count", total_pax == 648),
    ("✓", "Data loads without errors", routes is not None and len(routes) == 234),
    ("✓", "Top 5 destinations identified", len(dest_summary) == 5),
    ("?", "Cost calculations realistic", 0.10 <= (total_cost_all/total_pax) <= 1.00),
    ("?", "Fleet requirements reasonable", feeders_for_all > 0 and coaches_for_all > 0),
]

for symbol, check_name, result in checks:
    status = "PASS" if result else "FAIL"
    print(f"{symbol} {check_name:<40} [{status}]")

print("\n" + "="*100 + "\n")
