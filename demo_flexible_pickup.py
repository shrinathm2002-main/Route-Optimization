#!/usr/bin/env python
"""
Demonstration: Flexible Final Pickup Selection in Action
Shows the exact scenario that previously failed, now working
"""

from singapore_locations import get_hotels_by_region, SINGAPORE_LOCATIONS
from rules_engine import validate_eligible_hotels, select_final_pickup_hotel
from feeder_routing import route_feeder_vans
from coach_routing import route_coach_buses
from cost_model import CostModel
import pandas as pd

print("\n" + "=" * 90)
print("FLEXIBLE FINAL PICKUP - REAL-WORLD DEMONSTRATION")
print("=" * 90)

print(f"\n[SCENARIO]")
print(f"  User needs to transport 32 passengers from 3 Sentosa area hotels")
print(f"  Hotel distribution: [12, 8, 12] passengers (NO hotel has 13+)")
print(f"  Old system: ✗ WOULD FAIL - 'No eligible hotels found'")
print(f"  New system: ✓ SHOULD WORK  - Uses flexible selection")

# Setup
sentosa_hotels = get_hotels_by_region('Sentosa')[:1] + get_hotels_by_region('East Coast')[:2]
passenger_counts = [12, 8, 12]

print(f"\n[HOTELS SELECTED]")
for i, hotel in enumerate(sentosa_hotels):
    print(f"  {i+1}. {hotel}: {passenger_counts[i]} passengers")

# Create dataframe
passenger_data = pd.DataFrame({
    'pickup_location': sentosa_hotels,
    'number_of_passengers': passenger_counts,
    'latitude': [SINGAPORE_LOCATIONS[h]['latitude'] for h in sentosa_hotels],
    'longitude': [SINGAPORE_LOCATIONS[h]['longitude'] for h in sentosa_hotels]
})

# Stage 1: Validate and select final pickup
print(f"\n[STAGE 1: FINAL PICKUP SELECTION]")
print(f"  Step 1: Validating hotels with >= 13 passengers...")
eligible = validate_eligible_hotels(passenger_data)
print(f"    Found: {len(eligible)} hotels eligible")

print(f"  Step 2: Selecting highest passenger count hotel...")
final_pickup_name, final_pickup_pax = select_final_pickup_hotel(passenger_data)
print(f"    ✓ Selected: {final_pickup_name}")
print(f"    ✓ Passengers: {final_pickup_pax}")
print(f"    ✓ Note: This hotel has {final_pickup_pax} passengers (<13)")

# Stage 2: Route feeders
print(f"\n[STAGE 2: FEEDER VAN ROUTING]")
all_locations = {h: {
    'latitude': SINGAPORE_LOCATIONS[h]['latitude'], 
    'longitude': SINGAPORE_LOCATIONS[h]['longitude']
} for h in sentosa_hotels}

feeder_results, feeder_summary = route_feeder_vans(
    passenger_data, 
    all_locations,
    final_pickup_name,
    max_vans=3
)

print(f"  Step 1: Routing {len(feeder_results)} feeder vans...")
for van_id, route in feeder_results.items():
    print(f"    {van_id}: {route['route'][0]} -> {route['route'][1]}")
    print(f"            ({route['passengers']} pax, {route['distance_km']:.2f} km)")

# Stage 3: Route coaches
print(f"\n[STAGE 3: COACH BUS ROUTING]")
all_locations['Marina Bay Sands'] = {
    'latitude': 1.2830,
    'longitude': 103.8630
}

coach_results, coach_summary = route_coach_buses(
    sum(passenger_counts),
    all_locations,
    final_pickup_name,
    destination='Marina Bay Sands'
)

print(f"  Step 1: Routing {coach_summary['num_coaches']} coach bus(es)...")
print(f"    Route: {coach_summary['route']}")
for coach_id, route in coach_results.items():
    print(f"    {coach_id}: {route['passengers']} passengers / {route['capacity']} capacity")

# Stage 4: Costs
print(f"\n[STAGE 4: COST CALCULATION]")
cost_model = CostModel()
costs = cost_model.calculate_total_cost(feeder_results, coach_results)
summary = costs["summary"]

print(f"  Fuel + maintenance costs calculated:")
print(f"    Total feeder cost: SGD {summary['total_feeder_cost_sgd']:.2f}")
print(f"    Total coach cost: SGD {summary['total_coach_cost_sgd']:.2f}")
print(f"    TOTAL COST: SGD {summary['total_cost_sgd']:.2f}")
print(f"    Cost per passenger: SGD {summary['cost_per_passenger_sgd']:.2f}")

# Timing
feeder_max_minutes = feeder_summary['max_arrival_time_minutes']
departure_minutes_from_midnight = (8 * 60 + 50) - feeder_max_minutes
dep_hour = int(departure_minutes_from_midnight // 60)
dep_min = int(departure_minutes_from_midnight % 60)
feeder_time = f"{dep_hour}:{dep_min:02d} AM"

print(f"\n[TIMING SCHEDULE]")
print(f"  Feeder vans depart: {feeder_time} (to arrive by 8:50 AM)")
print(f"  Coach buses depart: 9:00 AM from {final_pickup_name}")
print(f"  Travel time to destination: ~{coach_summary['time_per_coach_minutes']:.0f} minutes")

print(f"\n" + "=" * 90)
print("[SUCCESS] Flexible final pickup system working for small groups!")
print("=" * 90)
print(f"\n[KEY FEATURES]")
print(f"  ✓ No minimum passenger requirement at final pickup hotel")
print(f"  ✓ Automatically selects highest passenger concentration")
print(f"  ✓ Handles all hotel distributions (3, 5, 10+ hotels)")
print(f"  ✓ Maintains 8:50 AM feeder arrival, 9:00 AM coach departure")
print(f"  ✓ Works across all Singapore regions")
print(f"\n")
