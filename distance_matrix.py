"""
Distance and travel time calculations for Singapore transport network.

Uses Haversine formula for straight-line distances and converts to
approximate road distances using a correction factor for Singapore's
urban road network.

Real-world calibration:
- Feeder speed: ~20 km/h (local routes, traffic lights, stops)
- Coach speed: ~40 km/h (highway routes, minimal stops)
- Road distance correction factor: ~1.15x (accounting for road curvature)
"""

import math


def haversine_distance(lat1, lon1, lat2, lon2):
    """
    Calculate great-circle distance between two points in km.
    
    Args:
        lat1, lon1: Starting point coordinates (degrees)
        lat2, lon2: Ending point coordinates (degrees)
    
    Returns:
        float: Distance in kilometers
    """
    R = 6371.0  # Earth's radius in km
    
    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)
    
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2) ** 2
    c = 2 * math.asin(math.sqrt(a))
    
    return R * c


def road_distance(lat1, lon1, lat2, lon2, correction_factor=1.15):
    """
    Calculate approximate road distance between two points.
    
    Uses haversine distance with a correction factor to account for
    road curvature and urban routing in Singapore.
    
    Args:
        lat1, lon1: Starting point coordinates (degrees)
        lat2, lon2: Ending point coordinates (degrees)
        correction_factor: Multiplier for great-circle distance (default 1.15 for Singapore)
    
    Returns:
        float: Road distance in kilometers
    """
    straight_distance = haversine_distance(lat1, lon1, lat2, lon2)
    return straight_distance * correction_factor


def travel_time_feeder(distance_km, speed_kmh=20):
    """
    Calculate feeder travel time for a given distance.
    
    Feeders travel local routes with traffic lights, passenger stops.
    Average speed: 20 km/h in urban Singapore.
    
    Args:
        distance_km: Distance in kilometers
        speed_kmh: Average speed (default 20 km/h)
    
    Returns:
        float: Travel time in minutes
    """
    return (distance_km / speed_kmh) * 60


def travel_time_coach(distance_km, speed_kmh=40):
    """
    Calculate coach travel time for a given distance.
    
    Coaches travel longer routes with fewer stops.
    Average speed: 40 km/h (East Coast Parkway, highways).
    
    Args:
        distance_km: Distance in kilometers
        speed_kmh: Average speed (default 40 km/h)
    
    Returns:
        float: Travel time in minutes
    """
    return (distance_km / speed_kmh) * 60


def distance_matrix(locations):
    """
    Generate distance matrix for all locations.
    
    Args:
        locations: Dict of location_name -> {latitude, longitude}
    
    Returns:
        dict: Nested dict of distances between all location pairs
    """
    distance_data = {}
    location_names = list(locations.keys())
    
    for i, loc1 in enumerate(location_names):
        distance_data[loc1] = {}
        lat1 = locations[loc1]["latitude"]
        lon1 = locations[loc1]["longitude"]
        
        for loc2 in location_names:
            lat2 = locations[loc2]["latitude"]
            lon2 = locations[loc2]["longitude"]
            
            dist = road_distance(lat1, lon1, lat2, lon2)
            distance_data[loc1][loc2] = dist
    
    return distance_data


if __name__ == "__main__":
    # Test distance calculations
    from data_generation import get_all_locations
    
    locations = get_all_locations()
    print("Sample Distance Calculations:")
    
    hotel1 = "Changi Airport Hotel"
    hotel2 = "Parkroyal on Pickering"
    dest = "Marina Bay Sands"
    
    lat1 = locations[hotel1]["latitude"]
    lon1 = locations[hotel1]["longitude"]
    lat2 = locations[hotel2]["latitude"]
    lon2 = locations[hotel2]["longitude"]
    lat3 = locations[dest]["latitude"]
    lon3 = locations[dest]["longitude"]
    
    dist_h1_h2 = road_distance(lat1, lon1, lat2, lon2)
    dist_h1_dest = road_distance(lat1, lon1, lat3, lon3)
    
    print(f"{hotel1} -> {hotel2}: {dist_h1_h2:.2f} km")
    print(f"  Feeder time: {travel_time_feeder(dist_h1_h2):.1f} minutes")
    
    print(f"{hotel1} -> {dest}: {dist_h1_dest:.2f} km")
    print(f"  Coach time: {travel_time_coach(dist_h1_dest):.1f} minutes")
    
    print("\nFull Distance Matrix:")
    dist_matrix = distance_matrix(locations)
    for from_loc, distances in list(dist_matrix.items())[:2]:
        print(f"\n{from_loc}:")
        for to_loc, dist in list(distances.items()):
            print(f"  -> {to_loc}: {dist:.2f} km")
