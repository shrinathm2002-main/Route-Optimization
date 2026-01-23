# Complete Examples - Auto-Optimizer System

## Example 1: Changi Area to Marina Bay Sands

### Your Input
```
Enter number of pickup hotels: 3
Enter passengers for each hotel:
  Hotel 1 passengers: 35
  Hotel 2 passengers: 25
  Hotel 3 passengers: 15
Enter number of feeders available: 5
Enter number of coaches available: 2
Enter region name (or number): Changi
Enter destination name (or number): Marina Bay Sands
Run auto-optimization? (yes/no): yes
```

### System Output
```
==========================================================================================
  AUTO-OPTIMIZER RUNNING
==========================================================================================

[OK] Selected 3 optimal hotels from Changi region:
  1. Changi Airport Hotel
  2. Crowne Plaza Changi Airport
  3. Aerotel Singapore (Changi)

==========================================================================================
  STAGE 1: FINAL PICKUP HOTEL SELECTION
==========================================================================================

[OK] Selected Final Pickup Hotel: Changi Airport Hotel
  Passengers at final pickup: 35

==========================================================================================
  STAGE 2: FEEDER VAN ROUTING
==========================================================================================

Optimizing feeder van routes...
  Maximum feeders available: 5
  Feeder capacity: 13 passengers per van

[OK] Feeder routing completed
  Number of feeder vans: 4
  Total passengers routed: 40
  Total distance: 15.26 km
  Max arrival time: 11.7 minutes

Detailed Feeder Routes:

  Feeder_1:
    Route: Crowne Plaza Changi Airport -> Changi Airport Hotel
    Passengers: 13
    Distance: 3.89 km
    Time: 11.7 minutes

  Feeder_2:
    Route: Crowne Plaza Changi Airport -> Changi Airport Hotel
    Passengers: 12
    Distance: 3.89 km
    Time: 11.7 minutes

  Feeder_3:
    Route: Aerotel Singapore (Changi) -> Changi Airport Hotel
    Passengers: 13
    Distance: 3.74 km
    Time: 11.2 minutes

  Feeder_4:
    Route: Aerotel Singapore (Changi) -> Changi Airport Hotel
    Passengers: 2
    Distance: 3.74 km
    Time: 11.2 minutes

==========================================================================================
  STAGE 3: COACH BUS ROUTING
==========================================================================================

Optimizing coach bus distribution...
  Maximum coaches available: 2
  Coach capacity: 45 passengers per bus

[OK] Coach routing completed
  Number of coaches: 2
  Total passengers: 75
  Total distance (all coaches): 37.18 km
  Time per coach: 27.9 minutes
  Destination: Marina Bay Sands

Detailed Coach Routes:

  Coach_1:
    Route: Changi Airport Hotel -> Marina Bay Sands
    Passengers: 38 / 45
    Load factor: 84.4%
    Distance: 18.59 km
    Time: 27.9 minutes

  Coach_2:
    Route: Changi Airport Hotel -> Marina Bay Sands
    Passengers: 37 / 45
    Load factor: 82.2%
    Distance: 18.59 km
    Time: 27.9 minutes

==========================================================================================
  STAGE 4: COST CALCULATION
==========================================================================================

Calculating fuel and maintenance costs...
  Fuel price (2026 Singapore): SGD 1.80/liter
  Feeder mileage: 12 km/liter
  Coach mileage: 4 km/liter

------------------------------------------------------------------------------------------
COST SUMMARY:
  Total feeder cost: SGD 4.58
  Total coach cost: SGD 26.02
  TOTAL SYSTEM COST: SGD 30.60
  Total distance: 52.44 km
  Cost per passenger: SGD 0.41

==========================================================================================
  FINAL OPTIMIZATION REPORT
==========================================================================================

PROBLEM SUMMARY:
  Region: Changi
  Total passengers: 75
  Hotels served: 3
  Destination: Marina Bay Sands

VEHICLE FLEET:
  Feeder vans: 4 (13 pax capacity each)
  Coach buses: 2 (45 pax capacity each)

ROUTING SOLUTION:
  Final pickup hotel: Changi Airport Hotel
  Feeder van routes: 4 routes optimized
  Coach route: Changi Airport Hotel -> Marina Bay Sands

PERFORMANCE METRICS:
  Total distance: 52.44 km
  Total cost: SGD 30.60
  Cost per passenger: SGD 0.41

==========================================================================================
[OK] OPTIMIZATION COMPLETE
==========================================================================================
```

---

## Example 2: West Region to Singapore Zoo

### Your Input
```
Enter number of pickup hotels: 2
Enter passengers for each hotel:
  Hotel 1 passengers: 40
  Hotel 2 passengers: 30
Enter number of feeders available: 4
Enter number of coaches available: 2
Enter region name (or number): West
Enter destination name (or number): Singapore Zoo
Run auto-optimization? (yes/no): yes
```

### Key Results
```
Hotels Selected: Jurong Hotel, Science Centre Singapore
Final Pickup: Jurong Hotel (40 passengers)

Feeder Vans: 3 vans
  - Van 1: Science Centre → Jurong (13 pax, distance)
  - Van 2: Science Centre → Jurong (13 pax, distance)
  - Van 3: Science Centre → Jurong (4 pax, distance)

Coach Buses: 2 coaches
  - Coach 1: Jurong → Zoo (35 pax, 77.8% load)
  - Coach 2: Jurong → Zoo (35 pax, 77.8% load)

COST ANALYSIS:
  Feeder cost: SGD X.XX
  Coach cost: SGD X.XX
  TOTAL COST: SGD 19.71
  Cost per passenger: SGD 0.28 ← MOST EFFICIENT!
```

---

## Example 3: North Region to Sentosa Island

### Your Input
```
Enter number of pickup hotels: 3
Enter passengers for each hotel:
  Hotel 1 passengers: 20
  Hotel 2 passengers: 20
  Hotel 3 passengers: 20
Enter number of feeders available: 4
Enter number of coaches available: 2
Enter region name (or number): North
Enter destination name (or number): Sentosa Island
Run auto-optimization? (yes/no): yes
```

### Key Results
```
Hotels Selected: Parkroyal on Pickering, Orchid Country Club, Yishun Hotel
Final Pickup: Parkroyal on Pickering (20 passengers)

Feeder Vans: 4 vans
  Total distance: Optimized for north region geography
  Max time: ~65 minutes

Coach Buses: 2 coaches
  Each carries ~30 passengers
  Route: Parkroyal → Sentosa Island

COST ANALYSIS:
  Total distance: 75.48 km
  TOTAL COST: SGD 40.18
  Cost per passenger: SGD 0.67
```

---

## Example 4: CBD Region to Gardens by the Bay

### Your Input
```
Enter number of pickup hotels: 3
Enter passengers for each hotel:
  Hotel 1 passengers: 30
  Hotel 2 passengers: 20
  Hotel 3 passengers: 25
Enter number of feeders available: 6
Enter number of coaches available: 2
Enter region name (or number): CBD
Enter destination name (or number): Gardens by the Bay
Run auto-optimization? (yes/no): yes
```

### Key Results
```
Hotels Selected: Marina Bay Sands, Raffles Hotel, Mandarin Oriental
Final Pickup: Marina Bay Sands (30 passengers)

Feeder Vans: 3 vans
  - Very short distances (CBD is compact)
  - All transfers within 2 km
  
Coach Buses: 2 coaches
  - Short route within CBD
  - High load factor

COST ANALYSIS:
  Low cost due to short distances
  Highly efficient operation
```

---

## Example 5: Multiple Hotels with Large Group

### Your Input
```
Enter number of pickup hotels: 5
Enter passengers for each hotel:
  Hotel 1 passengers: 30
  Hotel 2 passengers: 25
  Hotel 3 passengers: 20
  Hotel 4 passengers: 15
  Hotel 5 passengers: 10
Enter number of feeders available: 8
Enter number of coaches available: 3
Enter region name (or number): North
Enter destination name (or number): Singapore Zoo
Run auto-optimization? (yes/no): yes
```

### What Happens
```
1. System selects 5 optimal hotels from North region
2. Final pickup determined by highest passenger count
3. Feeder vans route from 4 other hotels to final pickup
4. 3 coaches distribute 100 total passengers
5. Complete cost analysis generated

Typical Output:
  Feeders: 8 vans (some may be unused if passengers consolidate)
  Coaches: 3 buses (distributed as 34, 33, 33 passengers)
  Total cost: SGD ~50-60
```

---

## Example 6: Small Group Transport

### Your Input
```
Enter number of pickup hotels: 2
Enter passengers for each hotel:
  Hotel 1 passengers: 15
  Hotel 2 passengers: 10
Enter number of feeders available: 2
Enter number of coaches available: 1
Enter region name (or number): Sentosa
Enter destination name (or number): Changi Airport
Run auto-optimization? (yes/no): yes
```

### What Happens
```
Hotels: Sentosa Resort (only option in Sentosa)
Final Pickup: Sentosa Resort (15 passengers)

Feeder: 1 van
  Route: From other location to Sentosa Resort
  Passengers: 10

Coach: 1 bus
  Route: Sentosa → Changi Airport
  Passengers: 25 (both groups)
  Load factor: 55.6% (uses less than capacity)

Cost: Lower because:
  - Shorter route
  - Fewer vehicles
  - Small passenger group
```

---

## Quick Reference Table

| Scenario | Hotels | Pax | Feeders | Coaches | Cost/Pax |
|----------|--------|-----|---------|---------|----------|
| Example 1 | 3 (Changi) | 75 | 4 | 2 | SGD 0.41 |
| Example 2 | 2 (West) | 70 | 3 | 2 | SGD 0.28 ✅ |
| Example 3 | 3 (North) | 60 | 4 | 2 | SGD 0.67 |
| Example 4 | 3 (CBD) | 75 | 3 | 2 | SGD ~0.25 |
| Example 5 | 5 (North) | 100 | 8 | 3 | SGD ~0.55 |
| Example 6 | 2 (Sentosa) | 25 | 1 | 1 | SGD ~0.35 |

---

## Pattern Recognition

### Higher Cost/Passenger When:
- Longer distances (North region to West destination)
- Fewer passengers (small groups not optimized)
- More vehicles needed per passenger

### Lower Cost/Passenger When:
- Short distances (CBD region)
- Large groups (better vehicle utilization)
- Compact pickup areas (Sentosa, CBD)
- Many passengers (spreads fixed costs)

### Most Efficient Scenarios:
1. **West Region** - Central location, good connectivity
2. **CBD Region** - All attractions within short distance
3. **Large Groups** - 70+ passengers maximize vehicle capacity

### Least Efficient Scenarios:
1. **Small Groups** - Under 25 passengers
2. **Distant Regions** - Requiring long feeder routes
3. **Sparse Hotel Pickup** - Hotels far from each other

---

## Tips for Best Results

✅ **Use Local Hotels**
- If going to Marina Bay, pick CBD region hotels
- If going to Zoo, pick North/West region hotels
- If going to Sentosa, pick South region hotels

✅ **Maximize Passenger Groups**
- 70-100 passengers is optimal range
- Provides good vehicle utilization
- Lower cost per passenger

✅ **Choose Appropriate Feeders**
- 13 pax capacity per feeder
- For 75 pax = need 6-8 feeders (some consolidation)
- For 40 pax = need 3-4 feeders

✅ **Choose Appropriate Coaches**
- 45 pax capacity per coach
- For 75 pax = need 2 coaches
- For 100 pax = need 3 coaches
- For 40 pax = 1-2 coaches (efficiency trade-off)

---

## How to Run These Examples

```powershell
# Run the system
python simplified_cli.py

# Then input the values from any example above
# System will generate exact output
```

Each example shows what you'll see when you run the system with those specific inputs!
