# Singapore Transport Route Optimizer - Automated CLI Guide

## Overview
The system now supports **fully automated route optimization** for any location across Singapore. Users can input:
- Number of pickup hotels
- Passengers at each hotel
- Destination location
- Number of feeders and coaches available

The system automatically generates optimized routes with full cost analysis.

## How to Use

### Interactive Mode (Recommended)
```bash
python main_cli.py
```

The system will guide you through:
1. **Hotel Selection** - Choose pickup hotels from the Singapore locations database
2. **Passenger Input** - Specify number of passengers at each hotel
3. **Destination Selection** - Choose any Singapore destination
4. **Fleet Configuration** - Specify max feeders and coaches available
5. **Optimization** - Automatic route optimization with cost analysis

### Example Interaction
```
SINGAPORE TRANSPORT ROUTE OPTIMIZER - INTERACTIVE MODE
Date: 2026-01-22 13:00:00

STEP 1: INPUT PICKUP HOTELS

AVAILABLE HOTELS IN SINGAPORE
   1. Changi Airport Hotel
   2. Crowne Plaza Changi Airport
   3. Aerotel Singapore (Changi)
   ... (20 hotels total)

Enter hotel details (or press 'done' when finished):

Hotel #1:
  Hotel name (or 'done'): Changi Airport Hotel
  Number of passengers: 51
  [OK] Added Changi Airport Hotel with 51 passengers

Hotel #2:
  Hotel name (or 'done'): Crowne Plaza Changi Airport
  Number of passengers: 13
  [OK] Added Crowne Plaza Changi Airport with 13 passengers

Hotel #3:
  Hotel name (or 'done'): done
  
[OK] Total passengers: 64

STEP 2: SELECT DESTINATION

AVAILABLE DESTINATIONS
   1. Marina Bay Sands
   2. Sentosa Island
   3. Changi Airport
   ... (8 destinations total)

Enter destination name: Marina Bay Sands
[OK] Destination selected: Marina Bay Sands

STEP 3: FLEET CONFIGURATION

Enter fleet capacity:
  Maximum number of feeder vans (default 5): 4
  Maximum number of coach buses (default 3): 2

[OK] Fleet config: 4 feeders, 2 coaches

CONFIGURATION SUMMARY
...
Run optimization? (yes/no): yes

OPTIMIZATION PIPELINE STARTED
...
FINAL OPTIMIZATION REPORT
...
[OK] Optimization successful!
```

## Available Locations Database

### Hotels (Pickup Points)
1. **Changi Airport Area**
   - Changi Airport Hotel
   - Crowne Plaza Changi Airport
   - Aerotel Singapore (Changi)

2. **East Coast Area**
   - Harrods Hotel (East Coast)
   - East Coast Resort

3. **North Region**
   - Parkroyal on Pickering
   - Orchid Country Club
   - Yishun Hotel

4. **Central Business District**
   - Raffles Hotel
   - Mandarin Oriental

5. **West Region (Jurong)**
   - Jurong Hotel
   - Science Centre Singapore

6. **Other Areas**
   - Bukit Timah Hotel
   - Hilton Singapore
   - Orchard Hotel
   - Marriott Singapore
   - Sentosa Resort
   - Marina Barrage
   - Geylang Hotel

### Destinations (20+ locations)
- Marina Bay Sands
- Sentosa Island
- Changi Airport
- Gardens by the Bay
- Universal Studios Singapore
- Singapore Zoo
- Bukit Timah Nature Reserve
- Jurong Bird Park
- ... and more

## System Capabilities

### Dynamic Route Optimization
- ✓ Any number of pickup hotels
- ✓ Any passenger distribution
- ✓ Any Singapore destination
- ✓ Configurable fleet size
- ✓ Automatic final pickup hotel selection
- ✓ Optimal feeder van routing (CVRP)
- ✓ Coach bus distribution
- ✓ Cost calculation (fuel + maintenance)
- ✓ Validation checks

### Output Information
1. **Feeder Van Routes**
   - Hotels covered
   - Passengers per van
   - Distance and time
   - Cost breakdown

2. **Coach Bus Routes**
   - Passengers per coach
   - Load factor
   - Distance and time
   - Cost breakdown

3. **Summary Metrics**
   - Total distance
   - Total cost
   - Cost per passenger
   - Vehicle utilization
   - Timing analysis

## Adding New Locations

To add new hotels or destinations, edit `singapore_locations.py`:

```python
SINGAPORE_LOCATIONS = {
    "Your Hotel Name": {"latitude": 1.3000, "longitude": 103.8000},
    # Add more...
}

DESTINATIONS = {
    "Your Destination": {"latitude": 1.2800, "longitude": 103.8300},
    # Add more...
}
```

## Command-Line Examples

### Example 1: Changi to Marina Bay Sands
```
Hotels: Changi Airport Hotel (51 pax), Crowne Plaza (13 pax)
Destination: Marina Bay Sands
Feeders: 4, Coaches: 2
```
**Result**: 2 feeder routes, 1 coach route, SGD 34.91 total cost

### Example 2: Multi-Region Tour
```
Hotels: Changi (51), Jurong (20), Orchard (15), North (10)
Destination: Sentosa Island
Feeders: 5, Coaches: 3
```
**Result**: Optimized routes covering 4 regions, cost ~SGD 50-60

### Example 3: Airport to Zoo
```
Hotels: Changi (40), East Coast (25), Yishun (15)
Destination: Singapore Zoo
Feeders: 3, Coaches: 2
```
**Result**: Northern route optimization, ~SGD 30-35 cost

## Technical Architecture

### Modules
- `singapore_locations.py` - Location database
- `cli_interface.py` - Interactive CLI
- `main_cli.py` - Automated pipeline
- `data_generation.py` - Dynamic passenger data
- `rules_engine.py` - Final pickup selection
- `feeder_routing.py` - CVRP optimization
- `coach_routing.py` - Distribution logic
- `cost_model.py` - Cost calculation
- `validation.py` - Solution validation

### Algorithms
1. **Final Pickup Selection** - Rules-based (highest eligible passengers)
2. **Feeder Routing** - Greedy nearest-neighbor CVRP
3. **Coach Distribution** - Even load balancing
4. **Cost Calculation** - Fuel + maintenance
5. **Validation** - Capacity and constraint checks

## Extending the System

### Custom Fleet Capacities
Modify in respective modules:
- Feeder capacity: `feeder_routing.py` (currently 13 pax)
- Coach capacity: `coach_routing.py` (currently 45 pax)

### Custom Pricing
Edit `cost_model.py`:
- Fuel price: SGD 1.80/liter (2026)
- Feeder mileage: 12 km/liter
- Coach mileage: 4 km/liter

### Custom Algorithms
Replace greedy algorithm with advanced optimization (e.g., Genetic Algorithm, Simulated Annealing, OR-Tools)

## Future Enhancements

- [ ] Real-time traffic integration
- [ ] Actual Singapore road network (instead of Haversine distance)
- [ ] Multi-destination support
- [ ] Driver shift optimization
- [ ] Fuel station routing
- [ ] Weather impact analysis
- [ ] REST API interface
- [ ] Web-based dashboard
- [ ] Mobile app integration

## Support

For issues or questions:
1. Check available locations in the database
2. Verify passenger counts are positive
3. Ensure destination is different from pickups
4. Check fleet size is sufficient

---

**Version**: 1.0  
**Date**: 2026-01-22  
**Status**: Production Ready
