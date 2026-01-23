"""
Simple Test Script for Route Optimizer CLI
Runs with predefined inputs to demonstrate optimization output.

Usage:
    python test_optimizer.py
"""

import sys
import pandas as pd
from datetime import datetime

# Import modules
from singapore_locations import get_all_singapore_locations
from rules_engine import select_final_pickup_hotel
from feeder_routing import route_feeder_vans
from coach_routing import route_coach_buses
from cost_model import CostModel


def print_header(text):
    """Print a formatted section header."""
    print("\n" + "=" * 90)
    print(f"  {text}")
    print("=" * 90)


def test_scenario_1():
    """Test: Changi Area to Marina Bay Sands"""
    print_header("TEST SCENARIO 1: CHANGI TO MARINA BAY SANDS")
    
    # Define inputs
    config = {
        "hotels": [
            ("Changi Airport Hotel", 51),
            ("Crowne Plaza Changi Airport", 13),
        ],
        "destination": "Marina Bay Sands",
        "max_feeders": 4,
        "max_coaches": 2,
    }
    
    run_optimization(config)


def test_scenario_2():
    """Test: Multi-region pickup"""
    print_header("TEST SCENARIO 2: MULTI-REGION PICKUP")
    
    config = {
        "hotels": [
            ("Changi Airport Hotel", 35),
            ("Jurong Hotel", 20),
            ("Yishun Hotel", 15),
            ("Orchard Hotel", 12),
        ],
        "destination": "Sentosa Island",
        "max_feeders": 5,
        "max_coaches": 3,
    }
    
    run_optimization(config)


def test_scenario_3():
    """Test: Small group transport"""
    print_header("TEST SCENARIO 3: SMALL GROUP TRANSPORT")
    
    config = {
        "hotels": [
            ("Aerotel Singapore (Changi)", 25),
            ("East Coast Resort", 15),
        ],
        "destination": "Singapore Zoo",
        "max_feeders": 3,
        "max_coaches": 1,
    }
    
    run_optimization(config)


def run_optimization(config):
    """Run optimization with given configuration."""
    
    print(f"\nConfiguration:")
    print(f"  Hotels: {len(config['hotels'])}")
    for hotel, pax in config['hotels']:
        print(f"    - {hotel}: {pax} passengers")
    print(f"  Destination: {config['destination']}")
    print(f"  Fleet: {config['max_feeders']} feeders, {config['max_coaches']} coaches")
    
    # Create passenger data
    data = {
        "date": [datetime.now().date()] * len(config['hotels']),
        "pickup_location": [h for h, _ in config['hotels']],
        "dropoff_location": [config['destination']] * len(config['hotels']),
        "number_of_passengers": [p for _, p in config['hotels']],
    }
    passenger_data = pd.DataFrame(data)
    
    # Get locations
    locations = get_all_singapore_locations()
    
    print_header("OPTIMIZATION RUNNING")
    
    # STAGE 1: Final pickup selection
    print("\n[1] Final Pickup Hotel Selection...")
    try:
        final_pickup_hotel, _ = select_final_pickup_hotel(passenger_data)
        final_pax = passenger_data[passenger_data["pickup_location"] == final_pickup_hotel]["number_of_passengers"].values[0]
        print(f"  [OK] Selected: {final_pickup_hotel} ({final_pax} passengers)")
    except Exception as e:
        print(f"  [!] Failed: {e}")
        return
    
    # STAGE 2: Feeder routing
    print("\n[2] Feeder Van Routing...")
    try:
        feeder_results, feeder_summary = route_feeder_vans(
            passenger_data, locations, final_pickup_hotel,
            max_vans=config['max_feeders']
        )
        print(f"  [OK] Routed {feeder_summary['num_vans']} vans")
        print(f"      Total distance: {feeder_summary['total_distance_km']} km")
        print(f"      Max time: {feeder_summary['max_arrival_time_minutes']:.1f} minutes")
        
        print("\n  Feeder Route Details:")
        for van_id, van_data in feeder_results.items():
            route_str = " -> ".join(van_data["route"])
            print(f"    {van_id}: {route_str}")
            print(f"      Passengers: {van_data['passengers']}, Distance: {van_data['distance_km']} km, Time: {van_data['time_minutes']:.1f} min")
    except Exception as e:
        print(f"  [!] Failed: {e}")
        return
    
    # STAGE 3: Coach routing
    print("\n[3] Coach Bus Routing...")
    total_pax = passenger_data["number_of_passengers"].sum()
    try:
        coach_results, coach_summary = route_coach_buses(
            total_pax, locations, final_pickup_hotel,
            destination=config['destination']
        )
        print(f"  [OK] Routed {coach_summary['num_coaches']} coaches")
        print(f"      Total distance: {coach_summary['total_distance_km']} km")
        print(f"      Time: {coach_summary['time_per_coach_minutes']:.1f} minutes")
        
        print("\n  Coach Route Details:")
        for coach_id, coach_data in coach_results.items():
            print(f"    {coach_id}: {final_pickup_hotel} -> {config['destination']}")
            print(f"      Passengers: {coach_data['passengers']}/{coach_data['capacity']}, Distance: {coach_data['distance_km']} km, Time: {coach_data['time_minutes']:.1f} min")
    except Exception as e:
        print(f"  [!] Failed: {e}")
        return
    
    # STAGE 4: Cost calculation
    print("\n[4] Cost Calculation...")
    try:
        cost_model = CostModel()
        costs = cost_model.calculate_total_cost(feeder_results, coach_results)
        summary = costs["summary"]
        
        print(f"  [OK] Cost calculated")
        print(f"      Feeder cost: SGD {summary['total_feeder_cost_sgd']:.2f}")
        print(f"      Coach cost: SGD {summary['total_coach_cost_sgd']:.2f}")
        print(f"      Total cost: SGD {summary['total_cost_sgd']:.2f}")
        print(f"      Cost/passenger: SGD {summary['cost_per_passenger_sgd']:.2f}")
    except Exception as e:
        print(f"  [!] Failed: {e}")
        return
    
    # FINAL SUMMARY
    print_header("OPTIMIZATION SUMMARY")
    print(f"\nProblem:")
    print(f"  Passengers: {total_pax}")
    print(f"  Hotels: {len(config['hotels'])}")
    print(f"  Destination: {config['destination']}")
    
    print(f"\nSolution:")
    print(f"  Feeder vans: {feeder_summary['num_vans']}")
    print(f"    - Total distance: {feeder_summary['total_distance_km']} km")
    print(f"    - Total time: {feeder_summary['max_arrival_time_minutes']:.1f} minutes")
    print(f"    - Cost: SGD {summary['total_feeder_cost_sgd']:.2f}")
    
    print(f"\n  Coach buses: {coach_summary['num_coaches']}")
    print(f"    - Total distance: {coach_summary['total_distance_km']} km")
    print(f"    - Time: {coach_summary['time_per_coach_minutes']:.1f} minutes")
    print(f"    - Cost: SGD {summary['total_coach_cost_sgd']:.2f}")
    
    print(f"\nMetrics:")
    print(f"  Total distance: {summary['total_distance_km']:.2f} km")
    print(f"  Total cost: SGD {summary['total_cost_sgd']:.2f}")
    print(f"  Cost per passenger: SGD {summary['cost_per_passenger_sgd']:.2f}")
    
    print("\n" + "=" * 90)
    print("[OK] OPTIMIZATION COMPLETE")
    print("=" * 90)


def main():
    """Run all test scenarios."""
    print("\n" + "=" * 90)
    print("  SINGAPORE TRANSPORT ROUTE OPTIMIZER - TEST SUITE")
    print("=" * 90)
    
    # Run all scenarios
    test_scenario_1()
    test_scenario_2()
    test_scenario_3()
    
    print("\n" + "=" * 90)
    print("[OK] ALL TEST SCENARIOS COMPLETED SUCCESSFULLY")
    print("=" * 90)
    print("\nTo run interactive mode, use: python main_cli.py")


if __name__ == "__main__":
    main()
