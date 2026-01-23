"""
Automated Route Optimizer CLI
Interactive terminal interface for Singapore transport optimization.

Features:
- Input any number of hotels and passengers
- Select from any Singapore location as destination
- Specify fleet capacity (feeders and coaches)
- Generates optimized routes with full cost analysis
- Outputs summary to terminal

Usage:
    python main_cli.py
"""

import sys
import os
from datetime import datetime

# Import CLI interface
from cli_interface import (
    get_input_interactively,
    display_config_summary,
    create_passenger_dataframe,
    create_locations_dict,
    print_header,
    print_subheader,
)

# Import optimization modules
from rules_engine import select_final_pickup_hotel
from feeder_routing import route_feeder_vans
from coach_routing import route_coach_buses
from cost_model import CostModel
from validation import validate_all


def run_optimization_pipeline(config):
    """
    Run the complete optimization pipeline with user configuration.
    
    Args:
        config: dict from get_input_interactively()
    
    Returns:
        dict: Optimization results
    """
    
    # Create dataframes from config
    passenger_data = create_passenger_dataframe(config)
    locations = create_locations_dict(config)
    
    print_header("OPTIMIZATION PIPELINE STARTED")
    print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # ============================================================================
    # STAGE 1: FINAL PICKUP HOTEL SELECTION
    # ============================================================================
    print_header("STAGE 1: FINAL PICKUP HOTEL SELECTION")
    
    try:
        final_pickup_hotel, eligibility = select_final_pickup_hotel(passenger_data)
        print(f"\n[OK] Selected Final Pickup Hotel: {final_pickup_hotel}")
        
        final_pax = passenger_data[passenger_data["pickup_location"] == final_pickup_hotel]["number_of_passengers"].values[0]
        print(f"  Passengers at final pickup: {final_pax}")
    except Exception as e:
        print(f"\n[!] Final pickup selection failed: {e}")
        return None
    
    # ============================================================================
    # STAGE 2: FEEDER VAN ROUTING
    # ============================================================================
    print_header("STAGE 2: FEEDER VAN ROUTING")
    
    print("\nOptimizing feeder van routes...")
    print(f"  Maximum feeders available: {config['max_feeders']}")
    print(f"  Feeder capacity: 13 passengers per van")
    
    try:
        feeder_results, feeder_summary = route_feeder_vans(
            passenger_data,
            locations,
            final_pickup_hotel,
            max_vans=config['max_feeders']
        )
    except ValueError as e:
        print(f"[!] Feeder routing failed: {e}")
        return None
    
    print(f"\n[OK] Feeder routing completed")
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
    
    total_passengers = passenger_data["number_of_passengers"].sum()
    print(f"\nOptimizing coach bus distribution...")
    print(f"  Maximum coaches available: {config['max_coaches']}")
    print(f"  Coach capacity: 45 passengers per bus")
    
    try:
        coach_results, coach_summary = route_coach_buses(
            total_passengers,
            locations,
            final_pickup_hotel,
            destination=config["destination"]
        )
    except ValueError as e:
        print(f"[!] Coach routing failed: {e}")
        return None
    
    print(f"\n[OK] Coach routing completed")
    print(f"  Number of coaches: {coach_summary['num_coaches']}")
    print(f"  Total passengers: {coach_summary['total_passengers']}")
    print(f"  Total distance (all coaches): {coach_summary['total_distance_km']} km")
    print(f"  Time per coach: {coach_summary['time_per_coach_minutes']:.1f} minutes")
    print(f"  Destination: {config['destination']}")
    
    print("\nDetailed Coach Routes:")
    for coach_id, coach_data in coach_results.items():
        route_str = f"{final_pickup_hotel} -> {config['destination']}"
        print(f"\n  {coach_id}:")
        print(f"    Route: {route_str}")
        print(f"    Passengers: {coach_data['passengers']} / {coach_data['capacity']}")
        print(f"    Load factor: {coach_data['load_factor']*100:.1f}%")
        print(f"    Distance: {coach_data['distance_km']} km")
        print(f"    Time: {coach_data['time_minutes']:.1f} minutes")
    
    # ============================================================================
    # STAGE 4: COST CALCULATION
    # ============================================================================
    print_header("STAGE 4: COST CALCULATION")
    
    print("\nCalculating fuel and maintenance costs...")
    print("  Fuel price (2026 Singapore): SGD 1.80/liter")
    print("  Feeder mileage: 12 km/liter")
    print("  Coach mileage: 4 km/liter")
    
    cost_model = CostModel()
    costs = cost_model.calculate_total_cost(feeder_results, coach_results)
    
    summary = costs["summary"]
    
    print("\n" + "-" * 90)
    print("COST SUMMARY:")
    print(f"  Total feeder cost: SGD {summary['total_feeder_cost_sgd']:.2f}")
    print(f"  Total coach cost: SGD {summary['total_coach_cost_sgd']:.2f}")
    print(f"  TOTAL SYSTEM COST: SGD {summary['total_cost_sgd']:.2f}")
    print(f"  Total distance: {summary['total_distance_km']:.2f} km")
    print(f"  Cost per passenger: SGD {summary['cost_per_passenger_sgd']:.2f}")
    
    # ============================================================================
    # FINAL REPORT
    # ============================================================================
    print_header("FINAL OPTIMIZATION REPORT")
    
    print("\nPROBLEM SUMMARY:")
    print(f"  Total passengers: {total_passengers}")
    print(f"  Hotels served: {len(config['hotels'])}")
    print(f"  Destination: {config['destination']}")
    
    print("\nVEHICLE FLEET:")
    print(f"  Feeder vans: {feeder_summary['num_vans']} (13 pax capacity each)")
    print(f"  Coach buses: {coach_summary['num_coaches']} (45 pax capacity each)")
    
    print("\nROUTING SOLUTION:")
    print(f"  Final pickup hotel: {final_pickup_hotel}")
    print(f"  Feeder van routes: {feeder_summary['num_vans']} routes optimized")
    print(f"  Coach route: {final_pickup_hotel} -> {config['destination']}")
    
    print("\nPERFORMANCE METRICS:")
    print(f"  Total distance: {summary['total_distance_km']:.2f} km")
    print(f"  Total cost: SGD {summary['total_cost_sgd']:.2f}")
    print(f"  Cost per passenger: SGD {summary['cost_per_passenger_sgd']:.2f}")
    
    print("\n" + "=" * 90)
    print("[OK] OPTIMIZATION COMPLETE")
    print("=" * 90)
    
    return {
        "config": config,
        "passenger_data": passenger_data,
        "locations": locations,
        "final_pickup_hotel": final_pickup_hotel,
        "feeder_results": feeder_results,
        "feeder_summary": feeder_summary,
        "coach_results": coach_results,
        "coach_summary": coach_summary,
        "costs": costs,
    }


def main():
    """Main entry point."""
    try:
        # Get interactive input
        config = get_input_interactively()
        
        # Display summary
        display_config_summary(config)
        
        # Confirm before running
        print("\n" + "=" * 90)
        confirm = input("Run optimization? (yes/no): ").strip().lower()
        
        if confirm != 'yes':
            print("[!] Optimization cancelled")
            return
        
        # Run optimization
        results = run_optimization_pipeline(config)
        
        if results:
            print("\n[OK] Optimization successful!")
        else:
            print("\n[!] Optimization failed!")
    
    except KeyboardInterrupt:
        print("\n\n[!] Optimization cancelled by user")
    except Exception as e:
        print(f"\n[!] Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
