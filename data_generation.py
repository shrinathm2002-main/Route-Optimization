"""
Data generation for Singapore tourist transport operation.

Creates realistic passenger pickup data for 5 hotels near Changi Airport
with a total of 90 passengers destined for Marina Bay Sands.

Real hotels used:
1. Changi Airport Hotel
2. Crowne Plaza Changi Airport
3. Aerotel Singapore (Changi)
4. Harrods Hotel (East Coast)
5. Parkroyal on Pickering

"""

import pandas as pd
from datetime import datetime

# Real hotel data near Changi Airport, Singapore
# Hotels spread across different areas with realistic distances
HOTELS = {
    "Changi Airport Hotel": {"code": "CAH", "latitude": 1.3581, "longitude": 103.9875},  # Final pickup - East (near airport)
    "Crowne Plaza Changi Airport": {"code": "CPC", "latitude": 1.3450, "longitude": 103.9600},  # ~3.5 km west
    "Aerotel Singapore (Changi)": {"code": "ATS", "latitude": 1.3680, "longitude": 104.0150},  # ~4 km northeast
    "Harrods Hotel (East Coast)": {"code": "HAR", "latitude": 1.3850, "longitude": 103.9200},  # ~12 km north-east (North Region)
    "Parkroyal on Pickering": {"code": "POP", "latitude": 1.4050, "longitude": 103.9000},  # ~18 km north-east (Yishun/Ang Mo Kio area)
}

# Marina Bay Sands destination (city center, far from hotels)
DESTINATION = {
    "name": "Marina Bay Sands",
    "code": "MBS",
    "latitude": 1.2830,
    "longitude": 103.8630,
}

def generate_passenger_data():
    """
    Generate passenger pickup data for the 5 hotels.
    
    Passenger distribution:
    - Hotel 1: 51 passengers (final pickup hotel - ensures remaining 39 fit in 3 feeders)
    - Hotel 2: 13 passengers (1 feeder load exactly)
    - Hotel 3: 13 passengers (1 feeder load exactly)
    - Hotel 4: 8 passengers (shared with another hotel in feeder)
    - Hotel 5: 5 passengers (shared with another hotel in feeder)
    
    Total: 90 passengers
    
    This distribution ensures:
    - Hotel 1 (51 pax) is clearly the final pickup (highest count, >13)
    - Remaining 39 passengers fit exactly in 3 feeders (13+13+13)
    - All hotels have >= 5 passengers (realistic)
    - Solution is mathematically feasible
    
    Returns:
        pd.DataFrame: Dataset with columns [date, pickup_location, dropoff_location, number_of_passengers]
    """
    
    data = {
        "date": [datetime(2026, 1, 20).date()] * 5,
        "pickup_location": list(HOTELS.keys()),
        "dropoff_location": [DESTINATION["name"]] * 5,
        "number_of_passengers": [51, 13, 13, 8, 5],
    }
    
    df = pd.DataFrame(data)
    
    # Validate total passengers
    total_passengers = df["number_of_passengers"].sum()
    assert total_passengers == 90, f"Total passengers must be 90, got {total_passengers}"
    
    return df


def get_hotel_coordinates():
    """
    Returns dictionary of hotel coordinates.
    
    Returns:
        dict: Hotel name -> {latitude, longitude}
    """
    return {
        name: {"latitude": info["latitude"], "longitude": info["longitude"]}
        for name, info in HOTELS.items()
    }


def get_destination_coordinates():
    """
    Returns destination coordinates for Marina Bay Sands.
    
    Returns:
        dict: {latitude, longitude}
    """
    return {"latitude": DESTINATION["latitude"], "longitude": DESTINATION["longitude"]}


def get_all_locations():
    """
    Returns all locations including hotels and destination.
    
    Returns:
        dict: All locations with coordinates
    """
    locations = get_hotel_coordinates()
    locations[DESTINATION["name"]] = get_destination_coordinates()
    return locations


if __name__ == "__main__":
    # Test data generation
    df = generate_passenger_data()
    print("Generated Passenger Data:")
    print(df)
    print(f"\nTotal Passengers: {df['number_of_passengers'].sum()}")
    print("\nHotel Coordinates:")
    for hotel, coords in get_hotel_coordinates().items():
        print(f"  {hotel}: {coords}")
    print(f"\nDestination: Marina Bay Sands at {get_destination_coordinates()}")
