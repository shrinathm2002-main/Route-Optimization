"""
Coach bus routing for the final leg from final pickup hotel to destination.

This is NOT a Vehicle Routing Problem (VRP).
This is a simple load distribution problem:

1. Consolidate all passengers at final pickup hotel
2. Calculate required number of coaches: ceil(total_passengers / 45)
3. Distribute passengers evenly across coaches
4. Each coach travels same route: final_pickup_hotel -> Marina Bay Sands

Model: Shortest-path / distance minimization (trivial: only one destination)

Coach constraints:
- Capacity: 45 passengers per coach
- Route: ONLY final_pickup_hotel -> Marina Bay Sands (no intermediate stops)
- Departure time: 09:00 AM (exactly)
"""

import math
from distance_matrix import road_distance, travel_time_coach


class CoachBus:
    """Represents a single coach bus route."""
    
    def __init__(self, coach_id, capacity=45):
        """
        Initialize a coach bus.
        
        Args:
            coach_id: str or int (unique identifier)
            capacity: int (passenger capacity, default 45)
        """
        self.coach_id = coach_id
        self.capacity = capacity
        self.passengers = 0
        self.distance_km = 0.0
        self.time_minutes = 0.0
    
    def load_passengers(self, num_passengers):
        """
        Load passengers onto the coach.
        
        Args:
            num_passengers: int
        
        Raises:
            ValueError: If exceeds capacity
        """
        if num_passengers > self.capacity:
            raise ValueError(
                f"Cannot load {num_passengers} passengers on coach {self.coach_id}: "
                f"exceeds capacity {self.capacity}"
            )
        self.passengers = num_passengers
    
    def set_route_distance_time(self, distance_km, time_minutes):
        """
        Set the distance and time for the coach route.
        
        Args:
            distance_km: float
            time_minutes: float
        """
        self.distance_km = distance_km
        self.time_minutes = time_minutes
    
    def to_dict(self):
        """Convert to dictionary representation."""
        return {
            "coach_id": self.coach_id,
            "passengers": self.passengers,
            "distance_km": round(self.distance_km, 2),
            "time_minutes": round(self.time_minutes, 2),
            "capacity": self.capacity,
            "load_factor": round(self.passengers / self.capacity, 3),
        }


def calculate_required_coaches(total_passengers, capacity=45):
    """
    Calculate number of coaches required.
    
    Args:
        total_passengers: int
        capacity: int (default 45)
    
    Returns:
        int: Minimum coaches needed
    """
    return math.ceil(total_passengers / capacity)


def distribute_passengers_evenly(total_passengers, num_coaches):
    """
    Distribute passengers evenly across coaches.
    
    Algorithm: Balance loads to minimize variance
    
    Args:
        total_passengers: int (90 in this case)
        num_coaches: int (number of coaches)
    
    Returns:
        list[int]: Passenger count for each coach
    
    Example:
        distribute_passengers_evenly(90, 2) -> [45, 45]
    """
    base_load = total_passengers // num_coaches
    remainder = total_passengers % num_coaches
    
    loads = []
    for i in range(num_coaches):
        if i < remainder:
            loads.append(base_load + 1)
        else:
            loads.append(base_load)
    
    return loads


def route_coach_buses(total_passengers, locations, final_pickup_hotel, destination="Marina Bay Sands"):
    """
    Route coach buses from final pickup hotel to destination.
    
    This is a trivial shortest-path problem (only one destination).
    All coaches follow the same route: final_pickup_hotel -> destination
    
    Args:
        total_passengers: int (total passengers consolidated at final pickup)
        locations: dict of location -> {latitude, longitude}
        final_pickup_hotel: str (pickup location)
        destination: str (destination, default "Marina Bay Sands")
    
    Returns:
        dict: Coach routes
        dict: Summary statistics
    
    Raises:
        ValueError: If inputs invalid
    """
    # Validate inputs
    if total_passengers <= 0:
        raise ValueError(f"Total passengers must be > 0, got {total_passengers}")
    
    if total_passengers > 90:
        raise ValueError(f"Total passengers exceeds 90: {total_passengers}")
    
    if final_pickup_hotel not in locations:
        raise ValueError(f"Final pickup hotel '{final_pickup_hotel}' not in locations")
    
    if destination not in locations:
        raise ValueError(f"Destination '{destination}' not in locations")
    
    # Calculate number of coaches required
    num_coaches = calculate_required_coaches(total_passengers, capacity=45)
    
    # Distribute passengers evenly
    passenger_loads = distribute_passengers_evenly(total_passengers, num_coaches)
    
    # Calculate route distance and time
    lat1 = locations[final_pickup_hotel]["latitude"]
    lon1 = locations[final_pickup_hotel]["longitude"]
    lat2 = locations[destination]["latitude"]
    lon2 = locations[destination]["longitude"]
    
    distance = road_distance(lat1, lon1, lat2, lon2)
    time = travel_time_coach(distance)
    
    # Create coach routes
    results = {}
    for i, num_passengers in enumerate(passenger_loads):
        coach_id = f"Coach_{i + 1}"
        coach = CoachBus(coach_id, capacity=45)
        coach.load_passengers(num_passengers)
        coach.set_route_distance_time(distance, time)
        results[coach_id] = coach.to_dict()
    
    # Calculate summary
    summary = {
        "num_coaches": num_coaches,
        "total_passengers": total_passengers,
        "total_distance_km": round(distance * num_coaches, 2),
        "time_per_coach_minutes": round(time, 2),
        "departure_time": "09:00 AM",
        "route": f"{final_pickup_hotel} -> {destination}",
    }
    
    return results, summary


if __name__ == "__main__":
    from data_generation import generate_passenger_data, get_all_locations
    from rules_engine import select_final_pickup_hotel
    
    # Test coach routing
    passenger_data = generate_passenger_data()
    locations = get_all_locations()
    final_hotel, _ = select_final_pickup_hotel(passenger_data)
    
    total_passengers = passenger_data["number_of_passengers"].sum()
    
    print(f"Final Pickup Hotel: {final_hotel}")
    print(f"Total Passengers: {total_passengers}")
    print("\nRouting coach buses...")
    
    results, summary = route_coach_buses(
        total_passengers,
        locations,
        final_hotel
    )
    
    print("\nCoach Bus Routes:")
    print("=" * 70)
    for coach_id, coach_data in results.items():
        print(f"\n{coach_id}:")
        print(f"  Passengers: {coach_data['passengers']} / {coach_data['capacity']}")
        print(f"  Load factor: {coach_data['load_factor']*100:.1f}%")
        print(f"  Distance: {coach_data['distance_km']} km")
        print(f"  Time: {coach_data['time_minutes']:.1f} minutes")
    
    print("\n" + "=" * 70)
    print("COACH SUMMARY:")
    print(f"  Number of coaches: {summary['num_coaches']}")
    print(f"  Total passengers: {summary['total_passengers']}")
    print(f"  Total distance: {summary['total_distance_km']} km")
    print(f"  Time per coach: {summary['time_per_coach_minutes']:.1f} minutes")
    print(f"  Departure time: {summary['departure_time']}")
    print(f"  Route: {summary['route']}")
