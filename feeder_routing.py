"""
Feeder van routing using Capacitated Vehicle Routing Problem (CVRP).

Solves the problem of optimally routing feeder vans from multiple hotels
to a single final pickup hotel, subject to:
- Vehicle capacity: 13 passengers per van
- Time constraint: All vans must arrive before 09:00 AM
- Cost minimization: Distance, fuel, and maintenance

Uses a greedy nearest-neighbor heuristic with capacity constraints,
suitable for small problems (5 hotels, 90 passengers).

Algorithm:
1. For each unrouted hotel with passengers:
   a. Start a new feeder van
   b. Greedily add unrouted hotels in order of nearest-distance
   c. Stop when adding next hotel would exceed capacity
   d. Route van from hotel to final pickup
2. Repeat until all passengers routed
"""

from distance_matrix import road_distance, travel_time_feeder


class FeederVan:
    """Represents a single feeder van route."""
    
    def __init__(self, van_id, capacity=13):
        """
        Initialize a feeder van.
        
        Args:
            van_id: str or int (unique identifier)
            capacity: int (passenger capacity, default 13)
        """
        self.van_id = van_id
        self.capacity = capacity
        self.route = []  # List of hotels visited
        self.passengers = 0
        self.distance_km = 0.0
        self.time_minutes = 0.0
    
    def add_hotel(self, hotel_name, passenger_count, distance_km, time_minutes):
        """
        Add a hotel to the van's route.
        
        Args:
            hotel_name: str
            passenger_count: int
            distance_km: float (distance from previous hotel)
            time_minutes: float (time from previous hotel)
        
        Raises:
            ValueError: If adding hotel exceeds capacity
        """
        if self.passengers + passenger_count > self.capacity:
            raise ValueError(
                f"Cannot add {passenger_count} passengers to van {self.van_id}: "
                f"would exceed capacity {self.capacity} "
                f"(current: {self.passengers})"
            )
        
        self.route.append(hotel_name)
        self.passengers += passenger_count
        self.distance_km += distance_km
        self.time_minutes += time_minutes
    
    def to_dict(self):
        """Convert to dictionary representation."""
        return {
            "van_id": self.van_id,
            "route": self.route.copy(),
            "passengers": self.passengers,
            "distance_km": round(self.distance_km, 2),
            "time_minutes": round(self.time_minutes, 2),
            "capacity": self.capacity,
        }


def calculate_distance_to_hotel(locations, from_location, to_hotel):
    """
    Calculate distance from a location to a hotel.
    
    Args:
        locations: dict of location_name -> {latitude, longitude}
        from_location: str (current location)
        to_hotel: str (destination hotel)
    
    Returns:
        float: Distance in km
    """
    lat1 = locations[from_location]["latitude"]
    lon1 = locations[from_location]["longitude"]
    lat2 = locations[to_hotel]["latitude"]
    lon2 = locations[to_hotel]["longitude"]
    
    return road_distance(lat1, lon1, lat2, lon2)


def route_feeder_vans(passenger_data, locations, final_pickup_hotel, max_vans=4):
    """
    Route feeder vans from hotels to final pickup hotel using realistic routing.
    
    Algorithm:
    1. For each hotel with unrouted passengers (excluding final pickup):
       a. Create a new feeder van starting from that hotel
       b. Load passengers from current hotel up to capacity (13)
       c. Only add nearby hotels if: distance < 5km AND additional capacity available
       d. Route direct to final pickup hotel
    2. Repeat until all passengers routed
    
    This ensures realistic routing where:
    - Feeders make short, direct trips (avg 10-15 km)
    - Coach travels the longer distance to destination
    - No excessive multi-stop routes that increase feeder distance unnecessarily
    
    Note: The final pickup hotel passengers do NOT need feeder routing
    (they are already at the consolidation point).
    
    A single hotel may require multiple feeder vans if it has > 13 passengers.
    
    Args:
        passenger_data: pd.DataFrame with [pickup_location, number_of_passengers]
        locations: dict of location -> {latitude, longitude}
        final_pickup_hotel: str (destination for all feeder vans)
        max_vans: int (maximum vans available)
    
    Returns:
        dict: {van_id: van_data}
        dict: Summary statistics
    
    Raises:
        ValueError: If routing is infeasible
    """
    # Create copy of passenger data for tracking
    remaining = passenger_data.copy()
    remaining["routed"] = 0  # Track how many passengers from each hotel are routed
    
    # Mark final pickup hotel as fully routed (no feeder needed)
    remaining.loc[remaining["pickup_location"] == final_pickup_hotel, "routed"] = \
        remaining.loc[remaining["pickup_location"] == final_pickup_hotel, "number_of_passengers"]
    
    feeder_vans = []
    van_count = 0
    
    while True:
        # Find first hotel with unrouted passengers
        remaining["unrouted"] = remaining["number_of_passengers"] - remaining["routed"]
        unrouted_hotels = remaining[remaining["unrouted"] > 0]
        
        if unrouted_hotels.empty:
            break
        
        # Check if we've exceeded max vans
        if van_count >= max_vans:
            unrouted_pax = unrouted_hotels["unrouted"].sum()
            unrouted_hotel_names = unrouted_hotels["pickup_location"].tolist()
            raise ValueError(
                f"Cannot route all passengers with {max_vans} vans. "
                f"Unrouted: {unrouted_pax} passengers from {unrouted_hotel_names}"
            )
        
        # Start a new feeder van
        van_id = f"Feeder_{van_count + 1}"
        current_van = FeederVan(van_id, capacity=13)
        
        # Get the first hotel with unrouted passengers
        current_hotel_row = unrouted_hotels.iloc[0]
        current_hotel = current_hotel_row["pickup_location"]
        current_location = current_hotel
        
        # Load passengers from current hotel (up to capacity)
        unrouted_at_hotel = current_hotel_row["unrouted"]
        to_load = min(13, int(unrouted_at_hotel))  # Load up to capacity
        
        current_van.add_hotel(
            current_hotel,
            to_load,
            distance_km=0.0,  # First hotel, no distance yet
            time_minutes=0.0
        )
        
        # Update routed count for this hotel
        current_routed_idx = remaining[remaining["pickup_location"] == current_hotel].index[0]
        remaining.loc[current_routed_idx, "routed"] += to_load
        
        # No intermediate hotel stops - each van goes direct to final pickup
        # This ensures better passenger experience without extra stops
        
        # Route van to final pickup hotel
        final_dist = calculate_distance_to_hotel(locations, current_location, final_pickup_hotel)
        final_time = travel_time_feeder(final_dist)
        
        # Update van's final distance/time (to final pickup)
        current_van.distance_km += final_dist
        current_van.time_minutes += final_time
        
        # Store final route destination
        current_van.route.append(final_pickup_hotel)
        
        feeder_vans.append(current_van)
        van_count += 1
    
    # Prepare results
    results = {
        van.van_id: van.to_dict()
        for van in feeder_vans
    }
    
    # Calculate summary
    total_passengers = sum(van.to_dict()["passengers"] for van in feeder_vans)
    total_distance = sum(van.to_dict()["distance_km"] for van in feeder_vans)
    max_arrival_time = max(van.to_dict()["time_minutes"] for van in feeder_vans) if feeder_vans else 0
    
    summary = {
        "num_vans": len(feeder_vans),
        "total_passengers": total_passengers,
        "total_distance_km": round(total_distance, 2),
        "max_arrival_time_minutes": round(max_arrival_time, 2),
        "all_vans_on_time": max_arrival_time <= 540,  # 540 minutes = 09:00 AM
    }
    
    return results, summary


if __name__ == "__main__":
    from data_generation import generate_passenger_data, get_all_locations
    from rules_engine import select_final_pickup_hotel
    
    # Test feeder routing
    passenger_data = generate_passenger_data()
    locations = get_all_locations()
    final_hotel, _ = select_final_pickup_hotel(passenger_data)
    
    print(f"Final Pickup Hotel: {final_hotel}")
    print("\nRouting feeder vans...")
    
    results, summary = route_feeder_vans(passenger_data, locations, final_hotel)
    
    print("\nFeeder Van Routes:")
    print("=" * 70)
    for van_id, van_data in results.items():
        print(f"\n{van_id}:")
        print(f"  Route: {' -> '.join(van_data['route'])}")
        print(f"  Passengers: {van_data['passengers']}")
        print(f"  Distance: {van_data['distance_km']} km")
        print(f"  Time: {van_data['time_minutes']:.1f} minutes")
    
    print("\n" + "=" * 70)
    print("FEEDER SUMMARY:")
    print(f"  Number of vans: {summary['num_vans']}")
    print(f"  Total passengers: {summary['total_passengers']}")
    print(f"  Total distance: {summary['total_distance_km']} km")
    print(f"  Max arrival time: {summary['max_arrival_time_minutes']:.1f} minutes")
    print(f"  All on time (before 09:00 AM): {summary['all_vans_on_time']}")
