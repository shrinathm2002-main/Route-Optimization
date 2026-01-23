"""
Simplified Auto-Optimizer CLI for Singapore Route Optimization

This is the new simplified input format:
1. Number of pickup hotels
2. Number of passengers in each hotel (automatic total calculation)
3. Number of feeders available
4. Number of coaches available
5. Choose region in Singapore
6. Choose destination

System automatically:
- Selects optimal hotels from chosen region
- Generates optimized routes
- Displays complete analysis
"""

import sys
from datetime import datetime
import pandas as pd

from singapore_locations import (
    get_regions, 
    get_hotels_by_region,
    select_optimal_hotels_for_region,
    get_destination_list,
    get_all_singapore_locations,
    validate_location
)
from rules_engine import select_final_pickup_hotel
from feeder_routing import route_feeder_vans
from coach_routing import route_coach_buses
from cost_model import CostModel


def print_header(text):
    """Print formatted header."""
    print("\n" + "=" * 90)
    print(f"  {text}")
    print("=" * 90)


def print_subheader(text):
    """Print formatted subheader."""
    print("\n" + "-" * 90)
    print(f"  {text}")
    print("-" * 90)


def display_regions():
    """Display all available regions."""
    print_subheader("AVAILABLE REGIONS IN SINGAPORE")
    regions = get_regions()
    for idx, region in enumerate(regions, 1):
        hotels = get_hotels_by_region(region)
        print(f"  {idx:2d}. {region:15s} - {len(hotels)} hotels available")
    print()


def display_destinations():
    """Display all available destinations."""
    print_subheader("AVAILABLE DESTINATIONS")
    destinations = get_destination_list()
    for idx, dest in enumerate(destinations, 1):
        print(f"  {idx:2d}. {dest}")
    print()


def get_simplified_input():
    """
    Get simplified input in exact format requested:
    1. Number of hotels
    2. Passengers in each hotel
    3. Number of feeders
    4. Number of coaches
    5. Region
    6. Destination
    """
    print_header("SINGAPORE TRANSPORT OPTIMIZER - SIMPLIFIED MODE")
    print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Step 1: Number of hotels
    while True:
        try:
            num_hotels = int(input("Enter number of pickup hotels: "))
            if num_hotels <= 0:
                print("[!] Must be > 0")
                continue
            break
        except ValueError:
            print("[!] Please enter a valid number")
    
    # Step 2: Passengers for each hotel
    passengers = []
    print(f"\nEnter passengers for each hotel:")
    for i in range(num_hotels):
        while True:
            try:
                pax = int(input(f"  Hotel {i+1} passengers: "))
                if pax <= 0:
                    print("  [!] Must be > 0")
                    continue
                passengers.append(pax)
                break
            except ValueError:
                print("  [!] Please enter a valid number")
    
    total_pax = sum(passengers)
    print(f"[OK] Total passengers: {total_pax}")
    
    # Step 3: Number of feeders
    while True:
        try:
            num_feeders = int(input("\nEnter number of feeders available: "))
            if num_feeders <= 0:
                print("[!] Must be > 0")
                continue
            break
        except ValueError:
            print("[!] Please enter a valid number")
    
    # Step 4: Number of coaches
    while True:
        try:
            num_coaches = int(input("Enter number of coaches available: "))
            # Allow 0 coaches if total passengers <= 13 (direct feeder to destination)
            if total_pax <= 13 and num_coaches >= 0:
                break
            elif num_coaches <= 0:
                print("[!] Must be > 0")
                continue
            break
        except ValueError:
            print("[!] Please enter a valid number")
    
    # Step 5: Choose region
    print_header("STEP 5: SELECT REGION")
    display_regions()
    
    while True:
        region_input = input("Enter region name (or number): ").strip()
        
        # Try as number first
        try:
            region_idx = int(region_input) - 1
            regions = get_regions()
            if 0 <= region_idx < len(regions):
                region = regions[region_idx]
                break
        except ValueError:
            pass
        
        # Try as name
        if region_input in get_regions():
            region = region_input
            break
        
        print("[!] Region not found. Please try again.")
    
    # Step 6: Choose destination
    print_header("STEP 6: SELECT DESTINATION")
    display_destinations()
    
    while True:
        dest_input = input("Enter destination name (or number): ").strip()
        
        # Try as number first
        try:
            dest_idx = int(dest_input) - 1
            destinations = get_destination_list()
            if 0 <= dest_idx < len(destinations):
                destination = destinations[dest_idx]
                break
        except ValueError:
            pass
        
        # Try as name
        if validate_location(dest_input):
            destination = dest_input
            break
        
        print("[!] Destination not found. Please try again.")
    
    return {
        "num_hotels": num_hotels,
        "passengers": passengers,
        "num_feeders": num_feeders,
        "num_coaches": num_coaches,
        "region": region,
        "destination": destination,
        "total_passengers": total_pax,
    }


def get_optimal_hotels(region, num_hotels):
    """
    Get optimal hotels from region.
    
    Args:
        region: str
        num_hotels: int
    
    Returns:
        list: Hotel names
    """
    available_hotels = get_hotels_by_region(region)
    
    if len(available_hotels) <= num_hotels:
        return available_hotels
    
    # Select evenly distributed hotels from region
    selected = []
    step = len(available_hotels) / num_hotels
    for i in range(num_hotels):
        idx = int(i * step)
        selected.append(available_hotels[idx])
    
    return selected


def run_auto_optimization(config):
    """
    Run automatic optimization with simplified config.
    """
    # Select optimal hotels from region
    hotels_list = get_optimal_hotels(config['region'], config['num_hotels'])
    
    # Create configuration with selected hotels
    hotel_configs = list(zip(hotels_list, config['passengers']))
    
    # Create locations dictionary
    all_locations = get_all_singapore_locations()
    
    # Create passenger dataframe
    data = {
        "date": [datetime.now().date()] * len(hotel_configs),
        "pickup_location": [h for h, _ in hotel_configs],
        "dropoff_location": [config['destination']] * len(hotel_configs),
        "number_of_passengers": [p for _, p in hotel_configs],
    }
    passenger_data = pd.DataFrame(data)
    
    # Check if total passengers < 13 (single feeder direct to destination)
    total_passengers = config['total_passengers']
    if total_passengers < 13:
        # Select primary hotel (highest passenger count) as pickup point
        primary_hotel = passenger_data.loc[passenger_data["number_of_passengers"].idxmax(), "pickup_location"]
        primary_pax = passenger_data.loc[passenger_data["number_of_passengers"].idxmax(), "number_of_passengers"]
        
        print_header("STAGE 2: FEEDER VAN ROUTING")
        
        print(f"\nOptimizing single feeder van route...")
        print(f"  Feeder vans available: {config['num_feeders']}")
        print(f"  Feeder capacity: 13 passengers per van")
        print(f"  Route: All hotels -> {config['destination']}")
        
        # For small groups with limited feeders, consolidate passengers
        try:
            from distance_matrix import road_distance, travel_time_feeder
            
            # Use primary hotel as consolidation point
            primary_hotel = passenger_data.loc[passenger_data["number_of_passengers"].idxmax(), "pickup_location"]
            primary_coords = all_locations.get(primary_hotel, {})
            dest_coords = all_locations.get(config['destination'], {})
            
            # Calculate distance from primary hotel (consolidation point) to destination
            if primary_coords and dest_coords:
                final_distance = road_distance(
                    primary_coords.get('latitude', 0),
                    primary_coords.get('longitude', 0),
                    dest_coords.get('latitude', 0),
                    dest_coords.get('longitude', 0)
                )
                travel_time = travel_time_feeder(final_distance)
            else:
                final_distance = 0
                travel_time = 0
            
            # Create single feeder result for direct route
            feeder_results = {}
            feeder_results["Feeder_1"] = {
                'passengers': total_passengers,
                'distance_km': final_distance,
                'time_minutes': travel_time,
                'route': [primary_hotel, config['destination']],
                'capacity': 13,
                'load_factor': total_passengers / 13
            }
            
            print(f"\n[OK] Feeder routing completed (direct to destination)")
            print(f"  Number of feeder vans: 1")
            print(f"  Total passengers: {total_passengers}")
            print(f"  Total distance: {final_distance:.2f} km")
            
            print(f"\nDetailed Feeder Route:")
            print(f"\n  Feeder_1:")
            print(f"    Route: {feeder_results['Feeder_1']['route'][0]} -> {feeder_results['Feeder_1']['route'][1]}")
            print(f"    Passengers: {feeder_results['Feeder_1']['passengers']}")
            print(f"    Distance: {feeder_results['Feeder_1']['distance_km']:.2f} km")
            print(f"    Time: {feeder_results['Feeder_1']['time_minutes']:.1f} minutes")
            
        except Exception as e:
            print(f"[!] Feeder routing failed: {e}")
            return None
        
        # Cost calculation
        print_header("STAGE 3: COST CALCULATION")
        
        cost_model = CostModel()
        costs = cost_model.calculate_total_cost(feeder_results, {})
        summary = costs["summary"]
        
        print("\n" + "-" * 90)
        print("COST SUMMARY:")
        print(f"  Total feeder cost: SGD {summary['total_feeder_cost_sgd']:.2f}")
        print(f"  Total coach cost: SGD 0.00 (not needed)")
        print(f"  TOTAL SYSTEM COST: SGD {summary['total_feeder_cost_sgd']:.2f}")
        print(f"  Total distance: {final_distance:.2f} km")
        print(f"  Cost per passenger: SGD {(summary['total_feeder_cost_sgd'] / total_passengers):.2f}")
        
        # Final report for small group
        print_header("FINAL OPTIMIZATION REPORT")
        
        print(f"\nPROBLEM SUMMARY:")
        print(f"  Region: {config['region']}")
        print(f"  Total passengers: {total_passengers}")
        print(f"  Hotels served: {len(hotels_list)}")
        print(f"  Destination: {config['destination']}")
        
        print(f"\nVEHICLE FLEET:")
        print(f"  Feeder vans: 1 (13 pax capacity)")
        print(f"  Coach buses: 0 (not needed)")
        
        print(f"\nROUTING SOLUTION:")
        print(f"  Direct feeder routing from all hotels to destination")
        print(f"  Primary pickup: {primary_hotel}")
        
        print(f"\nPERFORMANCE METRICS:")
        print(f"  Total distance: {final_distance:.2f} km")
        print(f"  Total cost: SGD {summary['total_feeder_cost_sgd']:.2f}")
        print(f"  Cost per passenger: SGD {(summary['total_feeder_cost_sgd'] / total_passengers):.2f}")
        
        print("\n" + "=" * 90)
        print("[OK] OPTIMIZATION COMPLETE")
        print("=" * 90 + "\n")
        return True
    
    try:
        final_pickup_hotel, _ = select_final_pickup_hotel(passenger_data)
        final_pax = passenger_data[passenger_data["pickup_location"] == final_pickup_hotel]["number_of_passengers"].values[0]
    except Exception as e:
        print(f"[!] Final pickup selection failed: {e}")
        return None
    
    print_header("STAGE 2: FEEDER VAN ROUTING")
    
    try:
        feeder_results, feeder_summary = route_feeder_vans(
            passenger_data,
            all_locations,
            final_pickup_hotel,
            max_vans=config['num_feeders']
        )
    except ValueError as e:
        print(f"[!] Feeder routing failed: {e}")
        return None
    
    # Calculate feeder departure time (8:50 AM - travel time)
    feeder_max_minutes = feeder_summary['max_arrival_time_minutes']
    departure_minutes_from_midnight = (8 * 60 + 50) - feeder_max_minutes
    
    if departure_minutes_from_midnight > 0:
        dep_hour = int(departure_minutes_from_midnight // 60)
        dep_min = int(departure_minutes_from_midnight % 60)
        if dep_hour >= 12:
            feeder_time = f"{dep_hour-12}:{dep_min:02d} PM"
        else:
            feeder_time = f"{dep_hour}:{dep_min:02d} AM"
    else:
        feeder_time = "Immediate departure"
    
    print(f"\n[TIMING] Feeder Schedule:")
    print(f"  All feeders must depart by: {feeder_time}")
    print(f"  All feeders arrive by: 8:50 AM at {final_pickup_hotel}")
    print(f"  Coach departure time: 9:00 AM from {final_pickup_hotel}")
    
    print("\nDetailed Feeder Routes:")
    for van_id, van_data in feeder_results.items():
        route_str = " -> ".join(van_data["route"])
        print(f"\n  {van_id}:")
        print(f"    Route: {route_str}")
        print(f"    Passengers: {van_data['passengers']}")
        print(f"    Distance: {van_data['distance_km']} km")
        print(f"    Time: {van_data['time_minutes']:.1f} minutes")
    
    print_header("STAGE 3: COACH BUS ROUTING")
    
    try:
        coach_results, coach_summary = route_coach_buses(
            total_passengers,
            all_locations,
            final_pickup_hotel,
            destination=config['destination']
        )
    except ValueError as e:
        print(f"[!] Coach routing failed: {e}")
        return None
    
    print("\nDetailed Coach Routes:")
    for coach_id, coach_data in coach_results.items():
        route_str = f"{final_pickup_hotel} -> {config['destination']}"
        print(f"\n  {coach_id}:")
        print(f"    Route: {route_str}")
        print(f"    Passengers: {coach_data['passengers']} / {coach_data['capacity']}")
        print(f"    Load factor: {coach_data['load_factor']*100:.1f}%")
        print(f"    Distance: {coach_data['distance_km']} km")
        print(f"    Time: {coach_data['time_minutes']:.1f} minutes")
    
    print_header("STAGE 4: COST CALCULATION")
    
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
    
    print_header("FINAL OPTIMIZATION REPORT")
    
    print(f"\nPROBLEM SUMMARY:")
    print(f"  Region: {config['region']}")
    print(f"  Total passengers: {total_passengers}")
    print(f"  Hotels served: {len(hotel_configs)}")
    print(f"  Destination: {config['destination']}")
    
    print(f"\nVEHICLE FLEET:")
    print(f"  Feeder vans: {feeder_summary['num_vans']} (13 pax capacity each)")
    print(f"  Coach buses: {coach_summary['num_coaches']} (45 pax capacity each)")
    
    print(f"\nROUTING SOLUTION:")
    print(f"  Final pickup hotel: {final_pickup_hotel}")
    print(f"  Feeder van routes: {feeder_summary['num_vans']} routes optimized")
    print(f"  Coach route: {final_pickup_hotel} -> {config['destination']}")
    
    print(f"\nPERFORMANCE METRICS:")
    print(f"  Total distance: {summary['total_distance_km']:.2f} km")
    print(f"  Total cost: SGD {summary['total_cost_sgd']:.2f}")
    print(f"  Cost per passenger: SGD {summary['cost_per_passenger_sgd']:.2f}")
    
    print(f"\nDEPARTURE SCHEDULE:")
    print(f"  Feeder vans departure: {feeder_time}")
    print(f"  Coach buses departure: 9:00 AM from {final_pickup_hotel}")
    print(f"  Estimated arrival: ~{coach_summary['time_per_coach_minutes']:.0f} minutes after 9:00 AM")
    
    print("\n" + "=" * 90)
    print("[OK] OPTIMIZATION COMPLETE")
    print("=" * 90)
    
    return {
        "config": config,
        "hotels": hotel_configs,
        "final_pickup": final_pickup_hotel,
        "feeder_summary": feeder_summary,
        "coach_summary": coach_summary,
        "cost_summary": summary,
    }


def main():
    """Main entry point."""
    try:
        # Get simplified input
        config = get_simplified_input()
        
        print_header("CONFIGURATION SUMMARY")
        print(f"\nRegion: {config['region']}")
        print(f"Number of hotels: {config['num_hotels']}")
        print(f"Passengers per hotel: {config['passengers']}")
        print(f"Total passengers: {config['total_passengers']}")
        print(f"Destination: {config['destination']}")
        print(f"Fleet: {config['num_feeders']} feeders, {config['num_coaches']} coaches")
        
        print("\n" + "=" * 90)
        confirm = input("Run auto-optimization? (yes/no): ").strip().lower()
        
        if confirm != 'yes':
            print("[!] Optimization cancelled")
            return
        
        # Run optimization
        results = run_auto_optimization(config)
    
    except KeyboardInterrupt:
        print("\n\n[!] Optimization cancelled by user")
    except Exception as e:
        print(f"\n[!] Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
