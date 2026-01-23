"""
Route Optimizer with Real Data Integration.

Runs the complete optimization pipeline using real data from Excel.
"""

from real_data_loader import load_real_data
import pandas as pd
from datetime import datetime
import math

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate distance in km between two coordinates."""
    R = 6371  # Earth radius in km
    
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    return R * c

class RealDataOptimizer:
    """Optimize routes using real transport data."""
    
    def __init__(self):
        """Initialize optimizer with real data."""
        self.loader = load_real_data()
        self.feeder_capacity = 13
        self.coach_capacity = 45
        self.feeder_cost_per_km = 0.35
        self.coach_cost_per_km = 0.35
    
    def get_menu(self):
        """Display main menu."""
        print("\n" + "="*90)
        print("  SINGAPORE ROUTE OPTIMIZER - REAL DATA MODE")
        print("="*90)
        print("\nOptions:")
        print("1. Optimize by Destination (select destination to optimize)")
        print("2. Optimize Top 5 Destinations (batch optimization)")
        print("3. Optimize All Passengers (full consolidation)")
        print("4. Compare Multiple Scenarios")
        print("5. Exit")
        print()
        
        choice = input("Select option (1-5): ").strip()
        return choice
    
    def optimize_by_destination(self):
        """Optimize routes for a specific destination."""
        print("\n" + "="*90)
        print("  SELECT DESTINATION")
        print("="*90)
        
        dests = self.loader.get_destinations()
        
        for i, dest in enumerate(dests, 1):
            count = len(self.loader.filter_by_destination(dest))
            pax = self.loader.filter_by_destination(dest)[['adult', 'child']].sum().sum()
            print(f"{i:2}. {dest:<50} ({pax:3} pax)")
        
        selection = input(f"\nSelect destination (1-{len(dests)}): ").strip()
        
        try:
            idx = int(selection) - 1
            if 0 <= idx < len(dests):
                destination = dests[idx]
                self.run_optimization_for_destination(destination)
            else:
                print("[ERROR] Invalid selection")
        except ValueError:
            print("[ERROR] Invalid input")
    
    def run_optimization_for_destination(self, destination):
        """Run full optimization for a specific destination."""
        print("\n" + "="*90)
        print(f"  OPTIMIZATION FOR: {destination}")
        print("="*90)
        
        # Filter data
        dest_data = self.loader.filter_by_destination(destination)
        
        # Aggregate by pickup location
        hotels = dest_data.groupby('From').agg({
            'adult': 'sum',
            'child': 'sum',
            'from_lati': 'first',
            'from_long': 'first'
        }).reset_index()
        
        hotels['total_passengers'] = hotels['adult'] + hotels['child']
        hotels = hotels.sort_values('total_passengers', ascending=False)
        
        # Get destination coordinates
        dest_row = dest_data.iloc[0]
        dest_lat = dest_row['to_lati']
        dest_long = dest_row['to_long']
        
        print(f"\nDate: {datetime.now().strftime('%Y-%m-%d')}")
        print(f"Destination: {destination}")
        print(f"Destination Coordinates: ({dest_lat}, {dest_long})")
        
        # Stage 1: Pickup Distribution
        print("\n" + "-"*90)
        print("STAGE 1: PICKUP HOTEL DISTRIBUTION")
        print("-"*90)
        
        total_passengers = hotels['total_passengers'].sum()
        print(f"Total passengers: {total_passengers}")
        print(f"Pickup locations: {len(hotels)}")
        print("\nHotel Distribution:")
        
        for i, row in hotels.iterrows():
            pct = (row['total_passengers'] / total_passengers) * 100
            print(f"  {row['From']:<45} {row['total_passengers']:3} pax ({pct:5.1f}%)")
        
        # Stage 2: Select final pickup (largest hotel)
        print("\n" + "-"*90)
        print("STAGE 2: FINAL PICKUP SELECTION")
        print("-"*90)
        
        final_pickup_hotel = hotels.iloc[0]
        final_pickup_name = final_pickup_hotel['From']
        final_pickup_lat = final_pickup_hotel['from_lati']
        final_pickup_long = final_pickup_hotel['from_long']
        
        print(f"Selected Final Pickup: {final_pickup_name}")
        print(f"Coordinates: ({final_pickup_lat}, {final_pickup_long})")
        print(f"Passengers at final pickup: {final_pickup_hotel['total_passengers']}")
        
        # Stage 3: Feeder Routing
        print("\n" + "-"*90)
        print("STAGE 3: FEEDER VAN ROUTING")
        print("-"*90)
        
        feeder_routes = []
        feeder_id = 1
        remaining_hotels = hotels[hotels['From'] != final_pickup_name].copy()
        
        print(f"\nFeeder consolidation to: {final_pickup_name}")
        print(f"Hotels to consolidate: {len(remaining_hotels)}")
        
        for i, row in remaining_hotels.iterrows():
            distance = haversine_distance(
                row['from_lati'], row['from_long'],
                final_pickup_lat, final_pickup_long
            )
            time_minutes = distance * 3  # Approximate 3 min per km
            cost = distance * self.feeder_cost_per_km
            
            feeder_routes.append({
                'feeder_id': feeder_id,
                'pickup': row['From'],
                'destination': final_pickup_name,
                'passengers': int(row['total_passengers']),
                'distance': distance,
                'time': time_minutes,
                'cost': cost
            })
            
            print(f"Feeder_{feeder_id}: {row['From']:<40} -> {final_pickup_name}")
            print(f"  Passengers: {int(row['total_passengers'])}, Distance: {distance:.2f} km, Time: {time_minutes:.1f} min, Cost: SGD {cost:.2f}")
            
            feeder_id += 1
        
        total_feeder_cost = sum(f['cost'] for f in feeder_routes)
        total_feeder_distance = sum(f['distance'] for f in feeder_routes)
        
        print(f"\nTotal Feeders: {len(feeder_routes)}")
        print(f"Total Feeder Distance: {total_feeder_distance:.2f} km")
        print(f"Total Feeder Cost: SGD {total_feeder_cost:.2f}")
        
        # Stage 4: Coach Routing
        print("\n" + "-"*90)
        print("STAGE 4: COACH BUS ROUTING")
        print("-"*90)
        
        coach_routes = []
        remaining_passengers = total_passengers
        coach_id = 1
        
        while remaining_passengers > 0:
            passengers_in_coach = min(remaining_passengers, self.coach_capacity)
            
            distance = haversine_distance(
                final_pickup_lat, final_pickup_long,
                dest_lat, dest_long
            )
            time_minutes = distance * 2.5  # Approximate 2.5 min per km
            cost = distance * self.coach_cost_per_km
            load_factor = (passengers_in_coach / self.coach_capacity) * 100
            
            coach_routes.append({
                'coach_id': coach_id,
                'pickup': final_pickup_name,
                'destination': destination,
                'passengers': passengers_in_coach,
                'distance': distance,
                'time': time_minutes,
                'cost': cost,
                'load_factor': load_factor
            })
            
            print(f"Coach_{coach_id}: {final_pickup_name} -> {destination}")
            print(f"  Passengers: {passengers_in_coach}/{self.coach_capacity} ({load_factor:.1f}% load)")
            print(f"  Distance: {distance:.2f} km, Time: {time_minutes:.1f} min, Cost: SGD {cost:.2f}")
            
            remaining_passengers -= passengers_in_coach
            coach_id += 1
        
        total_coach_cost = sum(c['cost'] for c in coach_routes)
        total_coach_distance = sum(c['distance'] for c in coach_routes)
        
        print(f"\nTotal Coaches: {len(coach_routes)}")
        print(f"Total Coach Distance: {total_coach_distance:.2f} km")
        print(f"Total Coach Cost: SGD {total_coach_cost:.2f}")
        
        # Stage 5: Cost Summary
        print("\n" + "-"*90)
        print("STAGE 5: COST SUMMARY")
        print("-"*90)
        
        total_cost = total_feeder_cost + total_coach_cost
        total_distance = total_feeder_distance + total_coach_distance
        cost_per_passenger = total_cost / total_passengers if total_passengers > 0 else 0
        
        print(f"\nFeeder Cost:          SGD {total_feeder_cost:>8.2f}")
        print(f"Coach Cost:           SGD {total_coach_cost:>8.2f}")
        print(f"{'─'*35}")
        print(f"TOTAL SYSTEM COST:    SGD {total_cost:>8.2f}")
        print(f"\nTotal Distance:       {total_distance:>8.2f} km")
        print(f"Total Passengers:     {total_passengers:>8} pax")
        print(f"Cost per Passenger:   SGD {cost_per_passenger:>8.2f}")
        
        # Final Summary
        print("\n" + "="*90)
        print("  OPTIMIZATION SUMMARY")
        print("="*90)
        
        print(f"\nDESTINATION: {destination}")
        print(f"DATE: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"\nPASSENGER DETAILS:")
        print(f"  Total passengers: {total_passengers}")
        print(f"  Pickup hotels: {len(hotels)}")
        print(f"  Final pickup: {final_pickup_name}")
        
        print(f"\nVEHICLE FLEET:")
        print(f"  Feeder vans: {len(feeder_routes)} (capacity: {self.feeder_capacity} pax)")
        print(f"  Coach buses: {len(coach_routes)} (capacity: {self.coach_capacity} pax)")
        
        print(f"\nROUTE PERFORMANCE:")
        print(f"  Total distance: {total_distance:.2f} km")
        print(f"  Total cost: SGD {total_cost:.2f}")
        print(f"  Cost per passenger: SGD {cost_per_passenger:.2f}")
        
        print("\n" + "="*90)
        print("[OK] OPTIMIZATION COMPLETE")
        print("="*90 + "\n")
    
    def optimize_top_destinations(self):
        """Optimize top 5 destinations."""
        print("\n" + "="*90)
        print("  BATCH OPTIMIZATION - TOP 5 DESTINATIONS")
        print("="*90)
        
        routes = self.loader.get_route_details()
        dest_summary = routes.groupby('To')['total_passengers'].sum().sort_values(ascending=False).head(5)
        
        total_system_cost = 0
        total_system_distance = 0
        total_system_passengers = 0
        
        for i, (destination, pax_count) in enumerate(dest_summary.items(), 1):
            print(f"\n[{i}/5] Optimizing: {destination} ({int(pax_count)} passengers)")
            
            dest_data = self.loader.filter_by_destination(destination)
            
            # Aggregate by pickup location
            hotels = dest_data.groupby('From').agg({
                'adult': 'sum',
                'child': 'sum',
                'from_lati': 'first',
                'from_long': 'first'
            }).reset_index()
            
            hotels['total_passengers'] = hotels['adult'] + hotels['child']
            
            # Get destination coordinates
            dest_row = dest_data.iloc[0]
            dest_lat = dest_row['to_lati']
            dest_long = dest_row['to_long']
            
            # Calculate costs
            final_hotel = hotels.sort_values('total_passengers', ascending=False).iloc[0]
            final_lat = final_hotel['from_lati']
            final_long = final_hotel['from_long']
            
            # Feeder cost
            feeder_cost = 0
            for _, row in hotels[hotels['From'] != final_hotel['From']].iterrows():
                distance = haversine_distance(
                    row['from_lati'], row['from_long'],
                    final_lat, final_long
                )
                feeder_cost += distance * self.feeder_cost_per_km
            
            # Coach cost
            coach_distance = haversine_distance(final_lat, final_long, dest_lat, dest_long)
            coach_cost = coach_distance * self.coach_cost_per_km
            
            total_cost = feeder_cost + coach_cost
            
            num_feeders = (int(pax_count - final_hotel['total_passengers']) + self.feeder_capacity - 1) // self.feeder_capacity
            num_coaches = (int(pax_count) + self.coach_capacity - 1) // self.coach_capacity
            
            print(f"  Cost: SGD {total_cost:.2f} | Fleet: {num_feeders} feeders, {num_coaches} coaches")
            
            total_system_cost += total_cost
            total_system_distance += coach_distance
            total_system_passengers += int(pax_count)
        
        # Summary
        print("\n" + "-"*90)
        print("BATCH OPTIMIZATION SUMMARY")
        print("-"*90)
        print(f"Total Passengers: {total_system_passengers}")
        print(f"Total Destinations: 5")
        print(f"Total System Cost: SGD {total_system_cost:.2f}")
        print(f"Average Cost per Passenger: SGD {total_system_cost/total_system_passengers:.2f}")
        print("="*90 + "\n")
    
    def optimize_all_passengers(self):
        """Optimize all passengers with complete consolidation."""
        print("\n" + "="*90)
        print("  FULL SYSTEM OPTIMIZATION - ALL PASSENGERS")
        print("="*90)
        
        routes = self.loader.get_route_details()
        total_passengers = int(routes['total_passengers'].sum())
        
        print(f"\nTotal Passengers to Optimize: {total_passengers}")
        print(f"Feeder Capacity: {self.feeder_capacity} pax")
        print(f"Coach Capacity: {self.coach_capacity} pax")
        
        # Calculate fleet needed
        num_feeders = (total_passengers + self.feeder_capacity - 1) // self.feeder_capacity
        num_coaches = (total_passengers + self.coach_capacity - 1) // self.coach_capacity
        
        # Estimate cost (avg 5km per feeder route, avg 20km coach routes)
        avg_feeder_distance = 5
        avg_coach_distance = 20
        
        feeder_cost = num_feeders * avg_feeder_distance * self.feeder_cost_per_km
        coach_cost = num_coaches * avg_coach_distance * self.coach_cost_per_km
        
        total_cost = feeder_cost + coach_cost
        cost_per_passenger = total_cost / total_passengers
        
        print("\n" + "-"*90)
        print("FLEET REQUIREMENTS:")
        print("-"*90)
        print(f"Feeder Vans: {num_feeders} (capacity {self.feeder_capacity} pax each)")
        print(f"Coach Buses: {num_coaches} (capacity {self.coach_capacity} pax each)")
        
        print("\n" + "-"*90)
        print("COST ESTIMATE:")
        print("-"*90)
        print(f"Feeder Cost (est. {avg_feeder_distance}km): SGD {feeder_cost:.2f}")
        print(f"Coach Cost (est. {avg_coach_distance}km): SGD {coach_cost:.2f}")
        print(f"{'─'*40}")
        print(f"TOTAL SYSTEM COST: SGD {total_cost:.2f}")
        print(f"Cost per Passenger: SGD {cost_per_passenger:.2f}")
        
        print("\n" + "="*90)
        print("[OK] SYSTEM CAPACITY ANALYSIS COMPLETE")
        print("="*90 + "\n")
    
    def run(self):
        """Run the optimizer."""
        self.loader.get_summary()
        
        while True:
            choice = self.get_menu()
            
            if choice == "1":
                self.optimize_by_destination()
            elif choice == "2":
                self.optimize_top_destinations()
            elif choice == "3":
                self.optimize_all_passengers()
            elif choice == "4":
                print("\n[INFO] Running all optimization scenarios...\n")
                print("\n--- SCENARIO 1: TOP 5 DESTINATIONS ---")
                self.optimize_top_destinations()
                print("\n--- SCENARIO 2: ALL PASSENGERS ---")
                self.optimize_all_passengers()
            elif choice == "5":
                print("\n[OK] Thank you for using the Route Optimizer!")
                break
            else:
                print("[ERROR] Invalid option. Please try again.")


if __name__ == "__main__":
    optimizer = RealDataOptimizer()
    optimizer.run()
