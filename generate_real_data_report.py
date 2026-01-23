"""
Direct real data report generation.

Generates a comprehensive report from your real data.
"""

from real_data_loader import load_real_data
import pandas as pd

print("\n" + "="*90)
print("  SINGAPORE TRANSPORT OPTIMIZER - REAL DATA REPORT")
print("="*90)
print()

# Load real data
loader = load_real_data()

# Generate summary
loader.get_summary()

# Show destinations
print("\n" + "="*90)
print("  AVAILABLE DESTINATIONS")
print("="*90)

dests = loader.get_destinations()
for i, dest in enumerate(dests, 1):
    count = len(loader.filter_by_destination(dest))
    pax = loader.filter_by_destination(dest)[['adult', 'child']].sum().sum()
    print(f"{i:2}. {dest:<40} ({count:3} bookings, {pax:3} passengers)")

# Top routes analysis
print("\n" + "="*90)
print("  TOP 20 ROUTES BY PASSENGER COUNT")
print("="*90)

routes = loader.get_route_details()

route_summary = routes.groupby(['From', 'To']).agg({
    'total_passengers': 'sum',
    'agent': 'count'
}).reset_index()

route_summary.columns = ['From', 'To', 'Passengers', 'Bookings']
route_summary = route_summary.sort_values('Passengers', ascending=False).head(20)

print(f"{'#':<3} {'From':<35} {'To':<35} {'Pax':>5} {'Bookings':>8}")
print("-"*90)

for i, row in route_summary.iterrows():
    print(f"{i+1:2}. {row['From']:<35} {row['To']:<35} {row['Passengers']:>5} {row['Bookings']:>8}")

# Consolidation analysis
print("\n" + "="*90)
print("  CONSOLIDATION ANALYSIS")
print("="*90)

print(f"\nTotal unique pickup locations: {len(routes['From'].unique())}")
print(f"Total unique destinations: {len(routes['To'].unique())}")
print(f"Total passengers: {int(routes['total_passengers'].sum())}")
print(f"Total bookings: {len(routes)}")

# Peak locations
print("\nTOP 15 PICKUP LOCATIONS:")
print("-"*90)

pickup_summary = routes.groupby('From')['total_passengers'].sum().sort_values(ascending=False).head(15)

total_pax = routes['total_passengers'].sum()

for i, (loc, count) in enumerate(pickup_summary.items(), 1):
    pct = (count / total_pax) * 100
    print(f"{i:2}. {loc:<50} {int(count):3} pax ({pct:5.1f}%)")

# Destination analysis
print("\nTOP 15 DESTINATIONS:")
print("-"*90)

dest_summary = routes.groupby('To')['total_passengers'].sum().sort_values(ascending=False).head(15)

for i, (dest, count) in enumerate(dest_summary.items(), 1):
    pct = (count / total_pax) * 100
    print(f"{i:2}. {dest:<50} {int(count):3} pax ({pct:5.1f}%)")

# Fleet estimation
print("\n" + "="*90)
print("  FLEET ESTIMATION FOR CONSOLIDATION")
print("="*90)

feeder_capacity = 13
coach_capacity = 45

total_passengers = int(routes['total_passengers'].sum())

# Scenarios
print(f"\nScenario A: Consolidate all {total_passengers} passengers")
print("-"*90)

feeders_needed_a = (total_passengers + feeder_capacity - 1) // feeder_capacity
coaches_needed_a = 1  # Single destination consolidation

cost_a = feeders_needed_a * 1.73 + coaches_needed_a * 15.87

print(f"Feeders (13 pax each): {feeders_needed_a}")
print(f"Coaches (45 pax each): {coaches_needed_a}")
print(f"Estimated cost: SGD {cost_a:.2f}")
print(f"Cost per passenger: SGD {cost_a/total_passengers:.2f}")

# Multi-destination scenario
print(f"\nScenario B: Optimize by destination")
print("-"*90)

total_cost_b = 0
total_feeders_b = 0
total_coaches_b = 0

for dest, pax_count in dest_summary.head(5).items():
    pax_count = int(pax_count)
    feeders = (pax_count + feeder_capacity - 1) // feeder_capacity
    coaches = 1
    cost = feeders * 1.73 + coaches * 15.87
    
    total_feeders_b += feeders
    total_coaches_b += coaches
    total_cost_b += cost
    
    print(f"{dest:<50} {pax_count:3} pax | {feeders} feeders + {coaches} coach | SGD {cost:.2f}")

print("-"*90)
print(f"{'Top 5 Destinations':<50} {int(dest_summary.head(5).sum()):3} pax | {total_feeders_b} feeders + {total_coaches_b} coaches | SGD {total_cost_b:.2f}")

# Data export option
print("\n" + "="*90)
print("  DATA EXPORT")
print("="*90)

agg = loader.aggregate_by_location()
print(f"\nAggregated data for {len(agg)} hotels:")
print(agg.head(10).to_string(index=False))
print(f"\n... and {len(agg)-10} more hotels")

print("\n" + "="*90)
print("  NEXT STEPS")
print("="*90)
print("""
1. Use real_data_cli.py for interactive analysis:
   python real_data_cli.py

2. Export to CSV for integration:
   - See REAL_DATA_GUIDE.md for details

3. Integrate with main optimizer:
   - Use real_data_loader.py functions in your optimization scripts
   - See examples in REAL_DATA_GUIDE.md

4. Customize for specific scenarios:
   - Filter by destination
   - Filter by date range
   - Group by agent or region
""")

print("="*90 + "\n")
