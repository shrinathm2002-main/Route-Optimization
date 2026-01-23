"""
Interactive CLI using CSV transport data.

Loads data from CSV file and provides optimization options based on actual bookings.
"""

from csv_data_loader import load_csv_data
import pandas as pd

def main():
    """Main interactive CLI for CSV data optimization."""
    
    print("\n" + "="*90)
    print("  SINGAPORE TRANSPORT OPTIMIZER - CSV DATA MODE")
    print("="*90)
    print("Loading data from CSV file...")
    print()
    
    # Load CSV data
    loader = load_csv_data()
    
    # Display summary
    loader.get_summary()
    
    # Show menu
    print("\n" + "="*90)
    print("  OPTIONS")
    print("="*90)
    print("1. View all destinations")
    print("2. View top routes by passenger volume")
    print("3. Generate optimization report")
    print("4. View detailed route information")
    print("5. View pickup time windows")
    print("6. Exit")
    print()
    
    while True:
        choice = input("Select option (1-6): ").strip()
        
        if choice == "1":
            view_all_destinations(loader)
        elif choice == "2":
            view_top_routes(loader)
        elif choice == "3":
            generate_report(loader)
        elif choice == "4":
            view_route_details(loader)
        elif choice == "5":
            view_pickup_windows(loader)
        elif choice == "6":
            print("[OK] Goodbye!")
            break
        else:
            print("[!] Invalid option. Please try again.")


def view_all_destinations(loader):
    """View all destinations."""
    print("\n" + "="*90)
    print("  ALL DESTINATIONS")
    print("="*90)
    
    destinations = loader.get_all_destinations()
    
    for idx, dest in enumerate(destinations, 1):
        count = loader.get_passengers_by_destination(dest)
        pct = (count / len(loader.df)) * 100
        print(f"{idx:2d}. {dest:40s} | {count:3d} pax ({pct:5.1f}%)")
    
    print("="*90 + "\n")


def view_top_routes(loader):
    """View top routes by passenger volume."""
    print("\n" + "="*90)
    print("  TOP ROUTES BY PASSENGER VOLUME")
    print("="*90)
    
    routes = loader.get_route_summary()
    
    print(f"\n{'#':>3} {'Origin':<30} {'Destination':<30} {'Passengers':>10}")
    print("-"*90)
    
    total_pax = 0
    for idx, route in enumerate(routes[:20], 1):
        print(f"{idx:3d} {route['origin']:<30} {route['destination']:<30} {route['total_passengers']:>4} pax ({route['total_passengers']/len(loader.df)*100:5.1f}%)")
        total_pax += route['total_passengers']
    
    print(f"\nTop 20 routes: {total_pax} passengers ({total_pax/len(loader.df)*100:.1f}%)")
    print("="*90 + "\n")


def view_route_details(loader):
    """View detailed route information."""
    print("\n" + "="*90)
    print("  DETAILED ROUTE INFORMATION")
    print("="*90)
    
    routes = loader.get_route_summary()
    
    print(f"\n{'#':>3} {'Origin':<30} {'Destination':<30} {'Adults':>6} {'Children':>8} {'Total':>6}")
    print("-"*90)
    
    for idx, route in enumerate(routes[:25], 1):
        print(f"{idx:3d} {route['origin']:<30} {route['destination']:<30} {route['adults']:>6} {route['children']:>8} {route['total_passengers']:>6}")
    
    print("="*90 + "\n")


def view_pickup_windows(loader):
    """View pickup time windows."""
    print("\n" + "="*90)
    print("  PICKUP TIME WINDOWS")
    print("="*90)
    
    windows = loader.get_pickup_windows()
    
    print(f"\n{'Window':<20} {'Records':>10} {'Unique Destinations':>20}")
    print("-"*90)
    
    for window, data in sorted(windows.items()):
        dest_count = len(data['destinations'])
        print(f"{window:<20} {data['count']:>10} {dest_count:>20}")
    
    print("="*90 + "\n")


def generate_report(loader):
    """Generate optimization report."""
    print("\n" + "="*90)
    print("  OPTIMIZATION REPORT")
    print("="*90)
    
    routes = loader.get_route_summary()
    
    print("\nTOP 15 ROUTES:")
    print("-"*90)
    
    for idx, route in enumerate(routes[:15], 1):
        pct = (route['total_passengers'] / len(loader.df)) * 100
        print(f"{idx:2d}. {route['origin']:<30} -> {route['destination']:<30} | {route['total_passengers']:3d} pax ({pct:5.1f}%)")
    
    print("\nCONSOLIDATION OPPORTUNITIES:")
    print("-"*90)
    
    total_unique_origins = loader.df['From'].nunique()
    total_unique_destinations = loader.df['To'].nunique()
    total_passengers = len(loader.df)
    avg_per_route = len(routes)
    
    print(f"Total unique pickup locations: {total_unique_origins}")
    print(f"Total unique destinations: {total_unique_destinations}")
    print(f"Total passengers: {total_passengers}")
    print(f"Average routes per destination: {avg_per_route / total_unique_destinations:.1f}")
    
    print("\nPEAK PICKUP LOCATIONS:")
    print("-"*90)
    
    top_locations = loader.df['From'].value_counts().head(10)
    for location, count in top_locations.items():
        pct = (count / len(loader.df)) * 100
        print(f"  {location:<45} {count:>3d} pax ({pct:5.1f}%)")
    
    print("\nPEAK DESTINATIONS:")
    print("-"*90)
    
    top_destinations = loader.df['To'].value_counts().head(10)
    for destination, count in top_destinations.items():
        pct = (count / len(loader.df)) * 100
        print(f"  {destination:<45} {count:>3d} pax ({pct:5.1f}%)")
    
    print("\n" + "="*90 + "\n")


if __name__ == "__main__":
    main()
