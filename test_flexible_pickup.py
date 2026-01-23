#!/usr/bin/env python
"""
Test script to verify flexible final pickup selection works correctly
Tests the scenario where no hotel has >= 13 passengers
"""

from singapore_locations import get_hotels_by_region, SINGAPORE_LOCATIONS
from rules_engine import validate_eligible_hotels, select_final_pickup_hotel
from feeder_routing import route_feeder_vans
from coach_routing import route_coach_buses
from cost_model import CostModel
import pandas as pd

def test_flexible_pickup_small_groups():
    """Test system with 3 hotels all having <13 passengers"""
    
    print("=" * 90)
    print("TEST: FLEXIBLE FINAL PICKUP - SMALL GROUPS (<13 passengers each)")
    print("=" * 90)
    
    # Test Case: 3 hotels with [12, 8, 12] passengers
    passengers = [12, 8, 12]
    total_passengers = sum(passengers)
    
    print(f"\nScenario:")
    print(f"  Hotel 1: {passengers[0]} passengers")
    print(f"  Hotel 2: {passengers[1]} passengers")
    print(f"  Hotel 3: {passengers[2]} passengers")
    print(f"  TOTAL: {total_passengers} passengers")
    print(f"  Note: NO hotel has >= 13 passengers")
    
    # Get sample hotels from Changi
    changi_hotel_names = get_hotels_by_region('Changi')[:3]
    changi_hotels = [SINGAPORE_LOCATIONS[name] for name in changi_hotel_names]
    
    print(f"\nSelected hotels:")
    for i, name in enumerate(changi_hotel_names):
        print(f"  {i+1}. {name}")
    
    # Create passenger dataframe
    passenger_data = pd.DataFrame({
        'pickup_location': changi_hotel_names,
        'number_of_passengers': passengers,
        'latitude': [h['latitude'] for h in changi_hotels],
        'longitude': [h['longitude'] for h in changi_hotels]
    })
    
    print(f"\nPASSENGER DATA:")
    print(passenger_data.to_string(index=False))
    
    # TEST: Validate eligible hotels (should now handle <13 gracefully)
    print(f"\n[TEST] Validating eligible hotels...")
    try:
        eligible = validate_eligible_hotels(passenger_data)
        print(f"[OK] Eligible hotels found: {len(eligible)} hotels")
        print(eligible[['pickup_location', 'number_of_passengers']].to_string(index=False))
    except ValueError as e:
        print(f"[FAIL] {e}")
        return False
    
    # TEST: Select final pickup hotel
    print(f"\n[TEST] Selecting final pickup hotel...")
    try:
        final_pickup_name, final_pickup_pax = select_final_pickup_hotel(passenger_data)
        print(f"[OK] Final pickup selected: {final_pickup_name}")
        print(f"     Passengers at pickup: {final_pickup_pax}")
    except Exception as e:
        print(f"[FAIL] {e}")
        return False
    
    # TEST: Route feeder vans
    print(f"\n[TEST] Routing feeder vans (3 available, 13 pax capacity each)...")
    try:
        all_locations = {name: {'latitude': SINGAPORE_LOCATIONS[name]['latitude'], 'longitude': SINGAPORE_LOCATIONS[name]['longitude']} 
                        for name in changi_hotel_names}
        feeder_results, feeder_summary = route_feeder_vans(
            passenger_data, 
            all_locations,
            final_pickup_name,
            max_vans=3
        )
        print(f"[OK] Feeder routing completed")
        print(f"     Feeders used: {feeder_summary['num_vans']}")
        print(f"     Total distance: {feeder_summary['total_distance_km']:.2f} km")
        print(f"     Max arrival time: {feeder_summary['max_arrival_time_minutes']:.1f} minutes")
    except Exception as e:
        print(f"[FAIL] {e}")
        return False
    
    # TEST: Route coach buses
    print(f"\n[TEST] Routing coach buses (1 available, 45 pax capacity)...")
    try:
        # Add destination to locations
        all_locations['Marina Bay Sands'] = {'latitude': 1.2830, 'longitude': 103.8630}
        coach_results, coach_summary = route_coach_buses(
            total_passengers,
            all_locations,
            final_pickup_name,
            destination='Marina Bay Sands'
        )
        print(f"[OK] Coach routing completed")
        print(f"     Coaches used: {coach_summary['num_coaches']}")
        print(f"     Total distance: {coach_summary['total_distance_km']:.2f} km")
        print(f"     Load factor: {(total_passengers/45)*100:.1f}%")
    except Exception as e:
        print(f"[FAIL] {e}")
        return False
    
    # TEST: Calculate costs
    print(f"\n[TEST] Calculating costs...")
    try:
        cost_model = CostModel()
        costs = cost_model.calculate_total_cost(feeder_results, coach_results)
        summary = costs["summary"]
        print(f"[OK] Cost calculation completed")
        print(f"     Total cost: SGD {summary['total_cost_sgd']:.2f}")
        print(f"     Cost per passenger: SGD {summary['cost_per_passenger_sgd']:.2f}")
    except Exception as e:
        print(f"[FAIL] {e}")
        return False
    
    print("\n" + "=" * 90)
    print("[SUCCESS] ALL TESTS PASSED - System handles flexible final pickup correctly!")
    print("=" * 90)
    return True

if __name__ == "__main__":
    success = test_flexible_pickup_small_groups()
    exit(0 if success else 1)
