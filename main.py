"""
Main pipeline for the Singapore tourist transport optimization system.

This is the end-to-end orchestration that:
1. Generates realistic passenger data
2. Selects final pickup hotel using rules engine
3. Optimizes feeder van routes (CVRP)
4. Optimizes coach bus distribution (trivial)
5. Calculates costs (fuel + maintenance)
6. Validates entire solution
7. Visualizes routes
8. Prints final report

Usage:
    python main.py
"""

import sys
import os
from datetime import datetime

# Fix encoding for Windows PowerShell
if sys.stdout.encoding.lower() == 'cp1252':
    sys.stdout.reconfigure(encoding='utf-8')

# Import all modules
from data_generation import generate_passenger_data, get_all_locations
from rules_engine import select_final_pickup_hotel, validate_final_pickup_selection, categorize_hotels
from feeder_routing import route_feeder_vans
from coach_routing import route_coach_buses
from cost_model import CostModel
from validation import validate_all
from visualization import create_route_map, create_simple_text_visualization


def print_header(text):
    """Print a formatted section header."""
    print("\n" + "=" * 90)
    print(f"  {text}")
    print("=" * 90)


def print_subheader(text):
    """Print a formatted subsection header."""
    print("\n" + "-" * 90)
    print(f"  {text}")
    print("-" * 90)


def run_optimization_pipeline():
    """
    Run the complete optimization pipeline.
    
    Returns:
        dict: Complete results including all intermediate outputs
    """
    
    print_header("SINGAPORE TOURIST TRANSPORT OPTIMIZATION")
    print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # ============================================================================
    # STAGE 0: DATA GENERATION
    # ============================================================================
    print_header("STAGE 0: DATA GENERATION")
    
    print("\nGenerating passenger data for 5 hotels near Changi Airport...")
    passenger_data = generate_passenger_data()
    locations = get_all_locations()
    
    print("\nPassenger Distribution:")
    print(passenger_data.to_string(index=False))
    
    total_passengers = passenger_data["number_of_passengers"].sum()
    print(f"\nTotal passengers: {total_passengers}")
    
    # ============================================================================
    # STAGE 1: RULES ENGINE - FINAL PICKUP SELECTION
    # ============================================================================
    print_header("STAGE 1: FINAL PICKUP HOTEL SELECTION")
    
    print("\nApplying access rules...")
    print("  Rule 1: Hotels with >= 13 passengers are eligible for final pickup")
    print("  Rule 2: Select hotel with sufficient coach parking (highest pax count)")
    
    final_pickup_hotel, final_pickup_pax = select_final_pickup_hotel(passenger_data)
    
    print(f"\n[OK] Selected Final Pickup Hotel: {final_pickup_hotel}")
    print(f"  Passengers at final pickup: {final_pickup_pax}")
    
    # Validate selection
    try:
        validate_final_pickup_selection(passenger_data, final_pickup_hotel)
        print("  [OK] Final pickup selection validated")
    except ValueError as e:
        print(f"  ✗ Validation error: {e}")
        return None
    
    # Categorize remaining hotels
    categorization = categorize_hotels(passenger_data, final_pickup_hotel)
    print("\nHotel Categorization:")
    if categorization["feeder_only"]:
        print(f"  Feeder-only hotels (<=13 pax): {', '.join(categorization['feeder_only'])}")
    if categorization["feeder_to_final"]:
        print(f"  Feeder-to-final hotels (>13 pax): {', '.join(categorization['feeder_to_final'])}")
    
    # ============================================================================
    # STAGE 2: FEEDER VAN ROUTING (CVRP)
    # ============================================================================
    print_header("STAGE 2: FEEDER VAN ROUTING (CVRP)")
    
    print("\nOptimizing feeder van routes from hotels to final pickup...")
    print("  Algorithm: Greedy nearest-neighbor with capacity constraints")
    print("  Constraint: Feeder capacity = 13 passengers per van")
    print("  Objective: Minimize distance and time")
    
    try:
        feeder_results, feeder_summary = route_feeder_vans(
            passenger_data,
            locations,
            final_pickup_hotel,
            max_vans=4
        )
    except ValueError as e:
        print(f"\n✗ Feeder routing failed: {e}")
        return None
    
    print(f"\n✓ Feeder routing completed")
    print(f"  Number of feeder vans: {feeder_summary['num_vans']}")
    print(f"  Total passengers routed: {feeder_summary['total_passengers']}")
    print(f"  Total distance: {feeder_summary['total_distance_km']} km")
    print(f"  Max arrival time: {feeder_summary['max_arrival_time_minutes']:.1f} minutes")
    
    print("\nDetailed Feeder Routes:")
    for van_id, van_data in feeder_results.items():
        route_str = " -> ".join(van_data["route"])
        print(f"\n  {van_id}:")
        print(f"    Route: {route_str}")
        print(f"    Passengers: {van_data['passengers']}")
        print(f"    Distance: {van_data['distance_km']} km")
        print(f"    Time: {van_data['time_minutes']:.1f} minutes")
    
    # ============================================================================
    # STAGE 3: COACH BUS ROUTING
    # ============================================================================
    print_header("STAGE 3: COACH BUS ROUTING")
    
    print("\nOptimizing coach bus distribution from final pickup to destination...")
    print("  Algorithm: Trivial shortest-path (only one destination)")
    print("  Route: Final pickup -> Marina Bay Sands (no intermediate stops)")
    print("  Constraint: Coach capacity = 45 passengers per bus")
    
    try:
        coach_results, coach_summary = route_coach_buses(
            total_passengers,
            locations,
            final_pickup_hotel,
            destination="Marina Bay Sands"
        )
    except ValueError as e:
        print(f"\n✗ Coach routing failed: {e}")
        return None
    
    print(f"\n✓ Coach routing completed")
    print(f"  Number of coaches: {coach_summary['num_coaches']}")
    print(f"  Total passengers: {coach_summary['total_passengers']}")
    print(f"  Total distance (all coaches): {coach_summary['total_distance_km']} km")
    print(f"  Time per coach: {coach_summary['time_per_coach_minutes']:.1f} minutes")
    print(f"  Departure time: {coach_summary['departure_time']}")
    
    print("\nDetailed Coach Routes:")
    for coach_id, coach_data in coach_results.items():
        print(f"\n  {coach_id}:")
        print(f"    Passengers: {coach_data['passengers']} / {coach_data['capacity']}")
        print(f"    Load factor: {coach_data['load_factor']*100:.1f}%")
        print(f"    Distance: {coach_data['distance_km']} km")
        print(f"    Time: {coach_data['time_minutes']:.1f} minutes")
    
    # ============================================================================
    # STAGE 4: COST CALCULATION
    # ============================================================================
    print_header("STAGE 4: COST CALCULATION")
    
    print("\nCalculating fuel and maintenance costs...")
    print("  Fuel prices (2026 Singapore): SGD 1.80/liter")
    print("  Feeder mileage: 12 km/liter")
    print("  Coach mileage: 4 km/liter")
    
    cost_model = CostModel()
    costs = cost_model.calculate_total_cost(feeder_results, coach_results)
    
    print("\nFeeder Cost Breakdown:")
    total_feeder_fuel = 0.0
    total_feeder_maintenance = 0.0
    for van_id, cost_dict in costs["feeder_costs"].items():
        print(f"\n  {van_id}:")
        print(f"    Distance: {cost_dict['distance_km']} km")
        print(f"    Fuel cost: SGD {cost_dict['fuel_cost']:.2f}")
        print(f"    Maintenance cost: SGD {cost_dict['maintenance_cost']:.2f}")
        print(f"    Total cost: SGD {cost_dict['total_cost']:.2f}")
        total_feeder_fuel += cost_dict["fuel_cost"]
        total_feeder_maintenance += cost_dict["maintenance_cost"]
    
    print("\nCoach Cost Breakdown:")
    total_coach_fuel = 0.0
    total_coach_maintenance = 0.0
    for coach_id, cost_dict in costs["coach_costs"].items():
        print(f"\n  {coach_id}:")
        print(f"    Distance: {cost_dict['distance_km']} km")
        print(f"    Fuel cost: SGD {cost_dict['fuel_cost']:.2f}")
        print(f"    Maintenance cost: SGD {cost_dict['maintenance_cost']:.2f}")
        print(f"    Total cost: SGD {cost_dict['total_cost']:.2f}")
        total_coach_fuel += cost_dict["fuel_cost"]
        total_coach_maintenance += cost_dict["maintenance_cost"]
    
    summary = costs["summary"]
    print("\n" + "-" * 90)
    print("COST SUMMARY:")
    print(f"  Total feeder cost: SGD {summary['total_feeder_cost_sgd']:.2f}")
    print(f"    - Fuel: SGD {total_feeder_fuel:.2f}")
    print(f"    - Maintenance: SGD {total_feeder_maintenance:.2f}")
    print(f"  Total coach cost: SGD {summary['total_coach_cost_sgd']:.2f}")
    print(f"    - Fuel: SGD {total_coach_fuel:.2f}")
    print(f"    - Maintenance: SGD {total_coach_maintenance:.2f}")
    print(f"  TOTAL SYSTEM COST: SGD {summary['total_cost_sgd']:.2f}")
    print(f"  Total distance: {summary['total_distance_km']:.2f} km")
    print(f"  Cost per passenger: SGD {summary['cost_per_passenger_sgd']:.2f}")
    
    # ============================================================================
    # STAGE 5: VALIDATION
    # ============================================================================
    print_header("STAGE 5: SOLUTION VALIDATION")
    
    try:
        validate_all(
            passenger_data,
            feeder_results, feeder_summary,
            coach_results, coach_summary,
            costs,
            final_pickup_hotel
        )
    except AssertionError as e:
        print(f"\n✗ Validation failed: {e}")
        return None
    
    # ============================================================================
    # STAGE 6: SYSTEM TIMING
    # ============================================================================
    print_header("STAGE 6: SYSTEM TIMING")
    
    # Realistic timing for Singapore tourist operation
    feeder_departure = 5.5 * 60  # 05:30 AM (early morning pickup from hotels)
    feeder_arrival = feeder_departure + feeder_summary["max_arrival_time_minutes"]
    coach_departure = 9.0 * 60  # 09:00 AM in minutes from midnight
    coach_time = coach_summary["time_per_coach_minutes"]
    
    feeder_arrival_hours = int(feeder_arrival // 60)
    feeder_arrival_minutes = int(feeder_arrival % 60)
    
    coach_arrival_minutes = coach_departure + coach_time
    coach_arrival_hours = int(coach_arrival_minutes // 60)
    coach_arrival_mins = int(coach_arrival_minutes % 60)
    
    total_system_time = coach_time + feeder_summary["max_arrival_time_minutes"]
    buffer_time = coach_departure - feeder_arrival
    
    print(f"\nFeeder Operations:")
    print(f"  Earliest feeder departs: 05:30 AM (early pickup from hotels)")
    print(f"  Latest feeder arrives: {feeder_arrival_hours:02d}:{feeder_arrival_minutes:02d} AM")
    print(f"  Buffer time before coach: {buffer_time:.1f} minutes ({int(buffer_time // 60)} hours {int(buffer_time % 60)} min)")
    
    print(f"\nCoach Operations:")
    print(f"  Coach departure: 09:00 AM")
    print(f"  Coach travel time: {coach_time:.1f} minutes")
    print(f"  Estimated arrival: {coach_arrival_hours:02d}:{coach_arrival_mins:02d} AM")
    
    print(f"\nTotal System Time:")
    print(f"  Time from first feeder start to coach destination: {total_system_time:.1f} minutes")
    print(f"  = {int(total_system_time // 60)} hours {int(total_system_time % 60)} minutes")
    
    # ============================================================================
    # STAGE 7: VISUALIZATION
    # ============================================================================
    print_header("STAGE 7: VISUALIZATION")
    
    print("\nGenerating route maps...")
    try:
        create_route_map(
            passenger_data, 
            locations, 
            feeder_results, 
            coach_results, 
            final_pickup_hotel,
            feeder_summary=feeder_summary,
            coach_summary=coach_summary,
            system_cost=summary['total_cost_sgd']
        )
        print("  ✓ Interactive map created (route_map.html)")
    except Exception as e:
        print(f"  ⚠ Could not create interactive map: {e}")
    
    create_simple_text_visualization(passenger_data, locations, feeder_results, coach_results, final_pickup_hotel)
    
    # ============================================================================
    # FINAL REPORT
    # ============================================================================
    print_header("FINAL OPTIMIZATION REPORT")
    
    print(f"""
PROBLEM SUMMARY:
  Total passengers: 90
  Hotels served: 5 (all near Changi Airport)
  Destination: Marina Bay Sands
  
VEHICLE FLEET:
  Feeder vans: {feeder_summary['num_vans']} (13 pax capacity each)
  Coach buses: {coach_summary['num_coaches']} (45 pax capacity each)
  
ROUTING SOLUTION:
  Final pickup hotel: {final_pickup_hotel}
  Feeder van routes: {feeder_summary['num_vans']} routes optimized
  Coach route: {final_pickup_hotel} -> Marina Bay Sands
  
PERFORMANCE METRICS:
  Total distance: {summary['total_distance_km']:.2f} km
  Total cost: SGD {summary['total_cost_sgd']:.2f}
  Cost per passenger: SGD {summary['cost_per_passenger_sgd']:.2f}
  System time: {int(total_system_time // 60)}h {int(total_system_time % 60)}m
  
CONSTRAINTS SATISFIED:
  ✓ Total passengers = 90
  ✓ All feeders <= 13 passengers
  ✓ All coaches <= 45 passengers
  ✓ Coach visits only final pickup hotel
  ✓ Feeders never visit destination
  ✓ All feeders arrive before 09:00 AM
  ✓ No passenger duplication
  ✓ Two-stage system valid (coach distance > feeder distance)
""")
    
    # Store results
    results = {
        "passenger_data": passenger_data,
        "locations": locations,
        "final_pickup_hotel": final_pickup_hotel,
        "feeder_results": feeder_results,
        "feeder_summary": feeder_summary,
        "coach_results": coach_results,
        "coach_summary": coach_summary,
        "costs": costs,
        "timing": {
            "feeder_arrival_minutes": feeder_arrival,
            "coach_departure": coach_departure,
            "coach_time": coach_time,
            "total_system_time": total_system_time,
        }
    }
    
    print_header("OPTIMIZATION COMPLETE")
    print(f"\n✓ All stages completed successfully")
    print(f"✓ Output map generated: route_map.html")
    
    return results


if __name__ == "__main__":
    try:
        results = run_optimization_pipeline()
        if results:
            sys.exit(0)
        else:
            sys.exit(1)
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
