"""
Cost model for fuel and maintenance.

No driver costs included (as per specification).

Fuel model:
- Feeder mileage: 12 km/liter
- Coach mileage: 4 km/liter
- Fuel price: configurable (SGD/liter)

Maintenance model:
- Cost proportional to distance traveled
- Maintenance rate: configurable (SGD/km)

Total cost calculation:
  total_cost = sum(feeder fuel cost) + sum(feeder maintenance cost)
             + sum(coach fuel cost) + sum(coach maintenance cost)
  
  cost_per_passenger = total_cost / num_passengers
"""


def calculate_fuel_cost(distance_km, mileage_kmpl, fuel_price_sgd):
    """
    Calculate fuel cost for a given distance.
    
    Args:
        distance_km: float (distance traveled)
        mileage_kmpl: float (fuel efficiency in km/liter)
        fuel_price_sgd: float (price per liter in SGD)
    
    Returns:
        float: Fuel cost in SGD
    """
    fuel_used = distance_km / mileage_kmpl
    return fuel_used * fuel_price_sgd


def calculate_maintenance_cost(distance_km, maintenance_rate_sgd_per_km):
    """
    Calculate maintenance cost for a given distance.
    
    Args:
        distance_km: float (distance traveled)
        maintenance_rate_sgd_per_km: float (maintenance cost per km)
    
    Returns:
        float: Maintenance cost in SGD
    """
    return distance_km * maintenance_rate_sgd_per_km


class CostModel:
    """Cost calculation model for feeder and coach vehicles."""
    
    def __init__(
        self,
        fuel_price_sgd=1.80,
        feeder_mileage=12,
        coach_mileage=4,
        feeder_maintenance_rate=0.15,
        coach_maintenance_rate=0.25,
    ):
        """
        Initialize cost model with default Singapore prices.
        
        Default values (as of 2026):
        - Fuel price: SGD 1.80/liter
        - Feeder (van) mileage: 12 km/liter
        - Coach mileage: 4 km/liter
        - Feeder maintenance: SGD 0.15/km
        - Coach maintenance: SGD 0.25/km
        
        Args:
            fuel_price_sgd: float (SGD/liter)
            feeder_mileage: float (km/liter)
            coach_mileage: float (km/liter)
            feeder_maintenance_rate: float (SGD/km)
            coach_maintenance_rate: float (SGD/km)
        """
        self.fuel_price_sgd = fuel_price_sgd
        self.feeder_mileage = feeder_mileage
        self.coach_mileage = coach_mileage
        self.feeder_maintenance_rate = feeder_maintenance_rate
        self.coach_maintenance_rate = coach_maintenance_rate
    
    def calculate_feeder_cost(self, distance_km):
        """
        Calculate total cost (fuel + maintenance) for a feeder van.
        
        Args:
            distance_km: float
        
        Returns:
            dict: {fuel_cost, maintenance_cost, total_cost}
        """
        fuel_cost = calculate_fuel_cost(
            distance_km,
            self.feeder_mileage,
            self.fuel_price_sgd
        )
        maintenance_cost = calculate_maintenance_cost(
            distance_km,
            self.feeder_maintenance_rate
        )
        
        return {
            "fuel_cost": round(fuel_cost, 2),
            "maintenance_cost": round(maintenance_cost, 2),
            "total_cost": round(fuel_cost + maintenance_cost, 2),
            "distance_km": round(distance_km, 2),
        }
    
    def calculate_coach_cost(self, distance_km):
        """
        Calculate total cost (fuel + maintenance) for a coach bus.
        
        Args:
            distance_km: float
        
        Returns:
            dict: {fuel_cost, maintenance_cost, total_cost}
        """
        fuel_cost = calculate_fuel_cost(
            distance_km,
            self.coach_mileage,
            self.fuel_price_sgd
        )
        maintenance_cost = calculate_maintenance_cost(
            distance_km,
            self.coach_maintenance_rate
        )
        
        return {
            "fuel_cost": round(fuel_cost, 2),
            "maintenance_cost": round(maintenance_cost, 2),
            "total_cost": round(fuel_cost + maintenance_cost, 2),
            "distance_km": round(distance_km, 2),
        }
    
    def calculate_total_cost(self, feeder_results, coach_results):
        """
        Calculate total system cost from feeder and coach results.
        
        Args:
            feeder_results: dict from feeder_routing.route_feeder_vans()
            coach_results: dict from coach_routing.route_coach_buses()
        
        Returns:
            dict: {
                feeder_costs: {van_id: cost_dict},
                coach_costs: {coach_id: cost_dict},
                summary: {
                    total_feeder_cost,
                    total_coach_cost,
                    total_cost,
                    total_distance,
                    num_passengers,
                    cost_per_passenger
                }
            }
        """
        # Calculate feeder costs
        feeder_costs = {}
        total_feeder_cost = 0.0
        total_feeder_distance = 0.0
        
        for van_id, van_data in feeder_results.items():
            cost_dict = self.calculate_feeder_cost(van_data["distance_km"])
            feeder_costs[van_id] = cost_dict
            total_feeder_cost += cost_dict["total_cost"]
            total_feeder_distance += van_data["distance_km"]
        
        # Calculate coach costs
        coach_costs = {}
        total_coach_cost = 0.0
        total_coach_distance = 0.0
        
        for coach_id, coach_data in coach_results.items():
            cost_dict = self.calculate_coach_cost(coach_data["distance_km"])
            coach_costs[coach_id] = cost_dict
            total_coach_cost += cost_dict["total_cost"]
            total_coach_distance += coach_data["distance_km"]
        
        # Calculate summary
        total_passengers = sum(v["passengers"] for v in coach_results.values())
        total_distance = total_feeder_distance + total_coach_distance
        total_cost = total_feeder_cost + total_coach_cost
        cost_per_passenger = total_cost / total_passengers if total_passengers > 0 else 0
        
        summary = {
            "total_feeder_cost_sgd": round(total_feeder_cost, 2),
            "total_coach_cost_sgd": round(total_coach_cost, 2),
            "total_cost_sgd": round(total_cost, 2),
            "total_distance_km": round(total_distance, 2),
            "num_passengers": total_passengers,
            "cost_per_passenger_sgd": round(cost_per_passenger, 2),
        }
        
        return {
            "feeder_costs": feeder_costs,
            "coach_costs": coach_costs,
            "summary": summary,
        }


if __name__ == "__main__":
    # Test cost model
    from data_generation import generate_passenger_data, get_all_locations
    from rules_engine import select_final_pickup_hotel
    from feeder_routing import route_feeder_vans
    from coach_routing import route_coach_buses
    
    # Generate data and routing
    passenger_data = generate_passenger_data()
    locations = get_all_locations()
    final_hotel, _ = select_final_pickup_hotel(passenger_data)
    
    feeder_results, _ = route_feeder_vans(passenger_data, locations, final_hotel)
    total_passengers = passenger_data["number_of_passengers"].sum()
    coach_results, _ = route_coach_buses(total_passengers, locations, final_hotel)
    
    # Calculate costs
    cost_model = CostModel()
    costs = cost_model.calculate_total_cost(feeder_results, coach_results)
    
    print("FEEDER COSTS:")
    print("=" * 70)
    for van_id, cost_dict in costs["feeder_costs"].items():
        print(f"\n{van_id}:")
        print(f"  Distance: {cost_dict['distance_km']} km")
        print(f"  Fuel cost: SGD {cost_dict['fuel_cost']:.2f}")
        print(f"  Maintenance cost: SGD {cost_dict['maintenance_cost']:.2f}")
        print(f"  Total cost: SGD {cost_dict['total_cost']:.2f}")
    
    print("\n\nCOACH COSTS:")
    print("=" * 70)
    for coach_id, cost_dict in costs["coach_costs"].items():
        print(f"\n{coach_id}:")
        print(f"  Distance: {cost_dict['distance_km']} km")
        print(f"  Fuel cost: SGD {cost_dict['fuel_cost']:.2f}")
        print(f"  Maintenance cost: SGD {cost_dict['maintenance_cost']:.2f}")
        print(f"  Total cost: SGD {cost_dict['total_cost']:.2f}")
    
    print("\n\nSUMMARY:")
    print("=" * 70)
    summary = costs["summary"]
    print(f"Total feeder cost: SGD {summary['total_feeder_cost_sgd']:.2f}")
    print(f"Total coach cost: SGD {summary['total_coach_cost_sgd']:.2f}")
    print(f"Total system cost: SGD {summary['total_cost_sgd']:.2f}")
    print(f"Total distance: {summary['total_distance_km']:.2f} km")
    print(f"Total passengers: {summary['num_passengers']}")
    print(f"Cost per passenger: SGD {summary['cost_per_passenger_sgd']:.2f}")
