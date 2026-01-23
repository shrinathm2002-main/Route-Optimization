"""
Interactive CLI for Singapore Transport Route Optimizer.

Allows users to input:
- Pickup hotels and passenger counts
- Destination
- Number of feeders and coaches
- Generates optimized routes via terminal
"""

import sys
import pandas as pd
from datetime import datetime
from singapore_locations import get_hotel_list, get_destination_list, get_all_singapore_locations, validate_location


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


def display_available_hotels():
    """Display all available hotels in Singapore."""
    print_subheader("AVAILABLE HOTELS IN SINGAPORE")
    hotels = get_hotel_list()
    for idx, hotel in enumerate(hotels, 1):
        print(f"  {idx:2d}. {hotel}")
    print()


def display_available_destinations():
    """Display all available destinations."""
    print_subheader("AVAILABLE DESTINATIONS")
    destinations = get_destination_list()
    for idx, dest in enumerate(destinations, 1):
        print(f"  {idx:2d}. {dest}")
    print()


def get_input_hotels():
    """
    Interactive input for pickup hotels and passenger counts.
    
    Returns:
        list: List of (hotel_name, passenger_count) tuples
    """
    print_header("STEP 1: INPUT PICKUP HOTELS")
    
    display_available_hotels()
    
    hotels_list = []
    total_pax = 0
    
    print("\nEnter hotel details (or press 'done' when finished):")
    hotel_num = 1
    
    while True:
        print(f"\nHotel #{hotel_num}:")
        hotel_name = input("  Hotel name (or 'done'): ").strip()
        
        if hotel_name.lower() == 'done':
            if not hotels_list:
                print("  ⚠ Please enter at least one hotel!")
                continue
            break
        
        if not validate_location(hotel_name):
            print(f"  [!] Hotel '{hotel_name}' not found. Please check the list above.")
            continue
        
        try:
            pax_count = int(input("  Number of passengers: "))
            if pax_count <= 0:
                print("  [!] Passenger count must be > 0")
                continue
        except ValueError:
            print("  [!] Please enter a valid number")
            continue
        
        hotels_list.append((hotel_name, pax_count))
        total_pax += pax_count
        hotel_num += 1
        print(f"  [OK] Added {hotel_name} with {pax_count} passengers")
    
    print(f"\n[OK] Total passengers: {total_pax}")
    return hotels_list


def get_input_destination():
    """
    Interactive input for destination.
    
    Returns:
        str: Destination name
    """
    print_header("STEP 2: SELECT DESTINATION")
    
    display_available_destinations()
    
    while True:
        dest = input("Enter destination name: ").strip()
        
        if not validate_location(dest):
            print(f"[!] Destination '{dest}' not found. Please try again.")
            continue
        
        print(f"[OK] Destination selected: {dest}")
        return dest


def get_input_fleet():
    """
    Interactive input for fleet configuration.
    
    Returns:
        tuple: (max_feeders, max_coaches)
    """
    print_header("STEP 3: FLEET CONFIGURATION")
    
    print("\nEnter fleet capacity:")
    
    while True:
        try:
            max_feeders = int(input("  Maximum number of feeder vans (default 5): ") or "5")
            if max_feeders <= 0:
                print("  [!] Must be > 0")
                continue
            break
        except ValueError:
            print("  [!] Please enter a valid number")
    
    while True:
        try:
            max_coaches = int(input("  Maximum number of coach buses (default 3): ") or "3")
            if max_coaches <= 0:
                print("  [!] Must be > 0")
                continue
            break
        except ValueError:
            print("  [!] Please enter a valid number")
    
    print(f"\n[OK] Fleet config: {max_feeders} feeders, {max_coaches} coaches")
    return max_feeders, max_coaches


def get_input_interactively():
    """
    Get all inputs interactively from user.
    
    Returns:
        dict: Configuration with hotels, destination, and fleet
    """
    print_header("SINGAPORE TRANSPORT ROUTE OPTIMIZER - INTERACTIVE MODE")
    print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Get hotels
    hotels = get_input_hotels()
    
    # Get destination
    destination = get_input_destination()
    
    # Get fleet config
    max_feeders, max_coaches = get_input_fleet()
    
    # Create configuration
    config = {
        "hotels": hotels,
        "destination": destination,
        "max_feeders": max_feeders,
        "max_coaches": max_coaches,
        "total_passengers": sum(pax for _, pax in hotels),
    }
    
    return config


def display_config_summary(config):
    """Display a summary of the configuration."""
    print_header("CONFIGURATION SUMMARY")
    
    print("\nPICKUP HOTELS:")
    for hotel, pax in config["hotels"]:
        print(f"  • {hotel}: {pax} passengers")
    
    print(f"\nDESTINATION: {config['destination']}")
    print(f"\nFLEET CAPACITY:")
    print(f"  • Feeder vans: {config['max_feeders']} (13 pax each)")
    print(f"  • Coach buses: {config['max_coaches']} (45 pax each)")
    print(f"\nTOTAL PASSENGERS: {config['total_passengers']}")


def create_passenger_dataframe(config):
    """
    Create a passenger dataframe from configuration.
    
    Args:
        config: dict from get_input_interactively()
    
    Returns:
        pd.DataFrame: Passenger data
    """
    data = {
        "date": [datetime.now().date()] * len(config["hotels"]),
        "pickup_location": [hotel for hotel, _ in config["hotels"]],
        "dropoff_location": [config["destination"]] * len(config["hotels"]),
        "number_of_passengers": [pax for _, pax in config["hotels"]],
    }
    
    return pd.DataFrame(data)


def create_locations_dict(config):
    """
    Create a locations dictionary from configuration.
    
    Args:
        config: dict from get_input_interactively()
    
    Returns:
        dict: All locations with coordinates
    """
    all_locs = get_all_singapore_locations()
    
    # Extract unique locations from config
    locations = {}
    
    # Add pickup hotels
    for hotel, _ in config["hotels"]:
        if hotel in all_locs:
            locations[hotel] = all_locs[hotel]
    
    # Add destination
    if config["destination"] in all_locs:
        locations[config["destination"]] = all_locs[config["destination"]]
    
    return locations


if __name__ == "__main__":
    # Test the CLI
    config = get_input_interactively()
    display_config_summary(config)
