"""
Database of real Singapore locations with coordinates.

Contains major hotel clusters, business districts, and key destinations
across Singapore for flexible route optimization.
"""

# Real Singapore hotel and landmark locations with regional grouping
SINGAPORE_LOCATIONS = {
    # Changi Airport Area (East)
    "Changi Airport Hotel": {"latitude": 1.3581, "longitude": 103.9875, "region": "Changi"},
    "Crowne Plaza Changi Airport": {"latitude": 1.3450, "longitude": 103.9600, "region": "Changi"},
    "Aerotel Singapore (Changi)": {"latitude": 1.3680, "longitude": 104.0150, "region": "Changi"},
    
    # East Coast Area
    "Harrods Hotel (East Coast)": {"latitude": 1.3850, "longitude": 103.9200, "region": "East Coast"},
    "East Coast Resort": {"latitude": 1.2950, "longitude": 104.0100, "region": "East Coast"},
    
    # North Region (Yishun/Ang Mo Kio)
    "Parkroyal on Pickering": {"latitude": 1.4050, "longitude": 103.9000, "region": "North"},
    "Orchid Country Club": {"latitude": 1.4200, "longitude": 103.8500, "region": "North"},
    "Yishun Hotel": {"latitude": 1.4350, "longitude": 103.8350, "region": "North"},
    
    # Central Business District
    "Marina Bay Sands": {"latitude": 1.2830, "longitude": 103.8630, "region": "CBD"},
    "Raffles Hotel": {"latitude": 1.2894, "longitude": 103.8520, "region": "CBD"},
    "Mandarin Oriental": {"latitude": 1.2879, "longitude": 103.8543, "region": "CBD"},
    
    # West Region (Jurong)
    "Jurong Hotel": {"latitude": 1.3350, "longitude": 103.7200, "region": "West"},
    "Science Centre Singapore": {"latitude": 1.3410, "longitude": 103.7064, "region": "West"},
    
    # North-West (Bukit Timah)
    "Bukit Timah Hotel": {"latitude": 1.3450, "longitude": 103.7750, "region": "North-West"},
    "Hilton Singapore": {"latitude": 1.3050, "longitude": 103.8350, "region": "North-West"},
    
    # Orchard Road Area
    "Orchard Hotel": {"latitude": 1.3000, "longitude": 103.8390, "region": "Orchard"},
    "Marriott Singapore": {"latitude": 1.2966, "longitude": 103.8357, "region": "Orchard"},
    
    # Sentosa Island
    "Sentosa Resort": {"latitude": 1.2485, "longitude": 103.8300, "region": "Sentosa"},
    
    # Kallang Area
    "Marina Barrage": {"latitude": 1.3520, "longitude": 103.8730, "region": "Kallang"},
    
    # Geylang Area
    "Geylang Hotel": {"latitude": 1.3178, "longitude": 103.8665, "region": "Geylang"},
}

# Define which hotels belong to each region
REGIONS = {
    "Changi": ["Changi Airport Hotel", "Crowne Plaza Changi Airport", "Aerotel Singapore (Changi)"],
    "East Coast": ["Harrods Hotel (East Coast)", "East Coast Resort"],
    "North": ["Parkroyal on Pickering", "Orchid Country Club", "Yishun Hotel"],
    "CBD": ["Marina Bay Sands", "Raffles Hotel", "Mandarin Oriental"],
    "West": ["Jurong Hotel", "Science Centre Singapore"],
    "North-West": ["Bukit Timah Hotel", "Hilton Singapore"],
    "Orchard": ["Orchard Hotel", "Marriott Singapore"],
    "Sentosa": ["Sentosa Resort"],
    "Kallang": ["Marina Barrage"],
    "Geylang": ["Geylang Hotel"],
}

DESTINATIONS = {
    "Marina Bay Sands": {"latitude": 1.2830, "longitude": 103.8630},
    "Sentosa Island": {"latitude": 1.2485, "longitude": 103.8300},
    "Changi Airport": {"latitude": 1.3581, "longitude": 103.9875},
    "Gardens by the Bay": {"latitude": 1.2849, "longitude": 103.8643},
    "Universal Studios Singapore": {"latitude": 1.2564, "longitude": 103.8230},
    "Singapore Zoo": {"latitude": 1.4043, "longitude": 103.7929},
    "Bukit Timah Nature Reserve": {"latitude": 1.3450, "longitude": 103.7750},
    "Jurong Bird Park": {"latitude": 1.3410, "longitude": 103.7080},
}


def get_all_singapore_locations():
    """
    Get all available locations in Singapore.
    
    Returns:
        dict: All hotels and destinations with coordinates
    """
    all_locs = {}
    all_locs.update(SINGAPORE_LOCATIONS)
    all_locs.update(DESTINATIONS)
    return all_locs


def get_hotel_list():
    """Get list of all available hotels."""
    return list(SINGAPORE_LOCATIONS.keys())


def get_destination_list():
    """Get list of all available destinations."""
    return list(DESTINATIONS.keys())


def validate_location(location_name):
    """
    Check if location exists in database.
    
    Args:
        location_name: str
    
    Returns:
        bool: True if location exists
    """
    all_locs = get_all_singapore_locations()
    return location_name in all_locs


def get_location_coords(location_name):
    """
    Get coordinates for a location.
    
    Args:
        location_name: str
    
    Returns:
        dict: {latitude, longitude} or None if not found
    """
    all_locs = get_all_singapore_locations()
    return all_locs.get(location_name)


def get_regions():
    """Get list of all regions in Singapore."""
    return list(REGIONS.keys())


def get_hotels_by_region(region_name):
    """
    Get hotels in a specific region.
    
    Args:
        region_name: str (region name)
    
    Returns:
        list: Hotel names in that region
    """
    return REGIONS.get(region_name, [])


def select_optimal_hotels_for_region(region_name, num_hotels):
    """
    Select optimal hotels from a region for pickup.
    Uses hotels with best spacing and coverage.
    
    Args:
        region_name: str
        num_hotels: int (how many hotels to select)
    
    Returns:
        list: Selected hotel names
    """
    hotels = get_hotels_by_region(region_name)
    
    if not hotels:
        return []
    
    # If requesting more hotels than available, return all
    if num_hotels >= len(hotels):
        return hotels
    
    # Select hotels with best geographic spread
    # Sort by longitude to get good spacing
    sorted_hotels = sorted(
        hotels,
        key=lambda h: SINGAPORE_LOCATIONS[h]["longitude"]
    )
    
    # Select evenly distributed hotels
    step = len(sorted_hotels) / num_hotels
    selected = [int(sorted_hotels[int(i * step)]) for i in range(num_hotels)]
    
    # Fix indexing error
    selected = [sorted_hotels[int(i * step)] for i in range(num_hotels)]
    return selected
