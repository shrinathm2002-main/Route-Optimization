"""
Interactive CLI using real transport data from Excel.

Loads real data and provides optimization options based on actual bookings.
"""

from real_data_loader import load_real_data
import pandas as pd

def main():
    """Main interactive CLI for real data optimization."""
    
    print("\n" + "="*90)
    print("  SINGAPORE TRANSPORT OPTIMIZER - REAL DATA MODE")
    print("="*90)
    print("Loading real data from Excel file...")
    print()
    
    # Load real data
    loader = load_real_data()
    
    # Display summary
    loader.get_summary()
    
    # Show menu
    print("\n" + "="*90)
    print("  OPTIONS")
    print("="*90)
    print("1. View aggregated passenger distribution")
    print("2. View all destinations")
    print("3. Optimize routes for specific destination")
    print("4. View detailed route information")
    print("5. Generate optimization report")
    print("6. Exit")
    print()
    
    choice = input("Select option (1-6): ").strip()
    
    if choice == "1":
        view_passenger_distribution(loader)
    elif choice == "2":
        view_destinations(loader)
    elif choice == "3":
        optimize_destination(loader)
    elif choice == "4":
        view_routes(loader)
    elif choice == "5":
        generate_report(loader)
    elif choice == "6":
        print("\n[OK] Goodbye!")
        return
    else:
        print("\n[ERROR] Invalid option")
        return


def view_passenger_distribution(loader):
    """Show passenger distribution by hotel."""
    print("\n" + "="*90)
    print("  PASSENGER DISTRIBUTION")
    print("="*90)
    
    agg = loader.aggregate_by_location()
    agg = agg.sort_values('Total', ascending=False)
    
    print(agg.to_string(index=False))
    
    print("\n" + "-"*90)
    print(f"Total Passengers: {agg['Total'].sum()}")
    print(f"Total Hotels: {len(agg)}")
    print(f"Average per hotel: {agg['Total'].mean():.1f}")
    print("="*90 + "\n")


def view_destinations(loader):
    """Show all available destinations."""
    print("\n" + "="*90)
    print("  AVAILABLE DESTINATIONS")
    print("="*90)
    
    dests = loader.get_destinations()
    
    for i, dest in enumerate(dests, 1):
        # Count trips to this destination
        count = len(loader.filter_by_destination(dest))
        print(f"{i:2}. {dest:<50} ({count} bookings)")
    
    print("="*90 + "\n")


def optimize_destination(loader):
    """Optimize routes for specific destination."""
    print("\n" + "="*90)
    print("  DESTINATION SELECTION")
    print("="*90)
    
    dests = loader.get_destinations()
    
    for i, dest in enumerate(dests, 1):
        count = len(loader.filter_by_destination(dest))
        print(f"{i:2}. {dest:<50} ({count} bookings)")
    
    selection = input(f"\nEnter destination number (1-{len(dests)}): ").strip()
    
    try:
        idx = int(selection) - 1
        if 0 <= idx < len(dests):
            selected_dest = dests[idx]
            show_optimization_analysis(loader, selected_dest)
        else:
            print("[ERROR] Invalid selection")
    except ValueError:
        print("[ERROR] Invalid input")


def show_optimization_analysis(loader, destination):
    """Show optimization analysis for destination."""
    print("\n" + "="*90)
    print(f"  OPTIMIZATION ANALYSIS FOR: {destination}")
    print("="*90)
    
    # Filter data for this destination
    dest_data = loader.filter_by_destination(destination)
    
    # Get unique hotels going to this destination
    hotels = dest_data['From'].unique()
    
    print(f"\nTotal bookings: {len(dest_data)}")
    print(f"Total passengers: {(dest_data['adult'] + dest_data['child']).sum()}")
    print(f"Pickup locations: {len(hotels)}")
    
    print("\nPassenger breakdown by hotel:")
    print("-" * 90)
    
    hotel_summary = dest_data.groupby('From').agg({
        'adult': 'sum',
        'child': 'sum',
        'from_lati': 'first',
        'from_long': 'first'
    }).reset_index()
    
    hotel_summary['total'] = hotel_summary['adult'] + hotel_summary['child']
    hotel_summary = hotel_summary.sort_values('total', ascending=False)
    
    for _, row in hotel_summary.iterrows():
        print(f"{row['From']:<50} {row['total']:3} pax (A:{row['adult']:2} C:{row['child']:2})")
    
    print("-" * 90)
    print(f"{'TOTAL':<50} {hotel_summary['total'].sum():3} pax")
    
    # Estimate fleet requirement
    print("\n" + "-"*90)
    print("FLEET REQUIREMENT ESTIMATE:")
    print("-" * 90)
    
    total_pax = hotel_summary['total'].sum()
    feeder_capacity = 13
    coach_capacity = 45
    
    # Simple estimation
    num_feeders = max(1, (total_pax + feeder_capacity - 1) // feeder_capacity)
    # After consolidation, how many coaches needed
    remaining = total_pax - (num_feeders * feeder_capacity)
    num_coaches = max(1, (remaining + coach_capacity - 1) // coach_capacity) if remaining > 0 else 1
    
    print(f"Total passengers to consolidate: {total_pax}")
    print(f"Estimated feeders (13 pax capacity): {num_feeders}")
    print(f"Estimated coaches (45 pax capacity): {num_coaches}")
    print(f"Estimated cost: SGD {(num_feeders * 1.73 + num_coaches * 15.87):.2f}")
    
    print("\n" + "="*90 + "\n")


def view_routes(loader):
    """View detailed route information."""
    print("\n" + "="*90)
    print("  DETAILED ROUTE INFORMATION")
    print("="*90)
    
    routes = loader.get_route_details()
    
    print("\nTop 20 routes by passenger count:")
    print("-" * 90)
    
    route_summary = routes.groupby(['From', 'To']).agg({
        'total_passengers': 'sum',
        'agent': 'count'
    }).reset_index()
    
    route_summary.columns = ['From', 'To', 'Passengers', 'Bookings']
    route_summary = route_summary.sort_values('Passengers', ascending=False).head(20)
    
    for i, row in route_summary.iterrows():
        print(f"{row['From']:<30} -> {row['To']:<30} | {row['Passengers']:3} pax | {row['Bookings']:2} bookings")
    
    print("="*90 + "\n")


def generate_report(loader):
    """Generate comprehensive optimization report."""
    print("\n" + "="*90)
    print("  OPTIMIZATION REPORT")
    print("="*90)
    
    # Get all data
    routes = loader.get_route_details()
    
    # Top routes
    print("\nTOP 15 ROUTES:")
    print("-" * 90)
    
    route_summary = routes.groupby(['From', 'To']).agg({
        'total_passengers': 'sum'
    }).reset_index()
    
    route_summary = route_summary.sort_values('total_passengers', ascending=False).head(15)
    
    for i, row in route_summary.iterrows():
        pct = (row['total_passengers'] / routes['total_passengers'].sum()) * 100
        print(f"{i+1:2}. {row['From']:<30} -> {row['To']:<30} | {row['total_passengers']:3} pax ({pct:5.1f}%)")
    
    # Consolidation opportunities
    print("\nCONSOLIDATION OPPORTUNITIES:")
    print("-" * 90)
    print(f"Total unique pickup locations: {len(routes['From'].unique())}")
    print(f"Total unique destinations: {len(routes['To'].unique())}")
    print(f"Total passengers: {routes['total_passengers'].sum()}")
    print(f"Average passengers per route: {routes.groupby(['From', 'To'])['total_passengers'].sum().mean():.1f}")
    
    # Peak locations
    print("\nPEAK PICKUP LOCATIONS:")
    print("-" * 90)
    
    pickup_summary = routes.groupby('From')['total_passengers'].sum().sort_values(ascending=False).head(10)
    
    for loc, count in pickup_summary.items():
        pct = (count / routes['total_passengers'].sum()) * 100
        print(f"  {loc:<50} {count:3} pax ({pct:5.1f}%)")
    
    print("\n" + "="*90 + "\n")


if __name__ == "__main__":
    main()
