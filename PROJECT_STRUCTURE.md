# PROJECT STRUCTURE & FILE REFERENCE

## Directory Layout

```
route_optimizer/
├── Python Modules (Core Implementation)
│   ├── main.py                    # Entry point - End-to-end pipeline orchestration
│   ├── data_generation.py         # Generate realistic passenger data for 5 hotels
│   ├── distance_matrix.py         # Distance and travel time calculations (Haversine)
│   ├── rules_engine.py            # Final pickup hotel selection logic
│   ├── feeder_routing.py          # CVRP solver for feeder van optimization
│   ├── coach_routing.py           # Coach bus load distribution (trivial)
│   ├── cost_model.py              # Fuel and maintenance cost calculation
│   ├── validation.py              # 9 fail-fast validation checks
│   └── visualization.py           # Route map and text visualization
│
├── Documentation
│   ├── README.md                  # Complete project documentation
│   ├── IMPLEMENTATION_SUMMARY.md  # Technical implementation details
│   ├── QUICK_START.md            # Quick start guide and troubleshooting
│   └── PROJECT_STRUCTURE.md      # This file
│
├── Outputs (Generated on Run)
│   └── route_map.html            # Interactive folium map
│
├── Environment
│   ├── .venv/                    # Python virtual environment
│   └── __pycache__/              # Python cache (auto-generated)
│
└── Configuration Files (Optional)
    └── (None - all config in Python code)
```

---

## Core Module Details

### 1. main.py (ENTRY POINT)
**Purpose:** Orchestrate complete optimization pipeline  
**Size:** ~360 lines  
**Dependencies:** All other modules  
**Key Function:** `run_optimization_pipeline()`

**What it does:**
- Stage 0: Load data
- Stage 1: Select final pickup hotel
- Stage 2: Optimize feeder routes
- Stage 3: Distribute coach loads
- Stage 4: Calculate costs
- Stage 5: Validate solution
- Stage 6: Analyze timing
- Stage 7: Visualize routes
- Prints comprehensive 7-stage report

**Usage:**
```bash
python main.py
```

---

### 2. data_generation.py
**Purpose:** Create realistic passenger data  
**Size:** ~80 lines  
**Dependencies:** pandas, datetime  
**Key Functions:** `generate_passenger_data()`, `get_hotel_coordinates()`

**What it does:**
- Define 5 real hotels near Changi Airport with GPS coordinates
- Generate passenger counts (total = 90)
- Validate data consistency
- Provide location data for distance calculations

**Key Data:**
```python
HOTELS = {
    "Changi Airport Hotel": {latitude: 1.3581, longitude: 103.9875},
    "Crowne Plaza Changi Airport": {latitude: 1.3575, longitude: 103.9862},
    "Aerotel Singapore (Changi)": {latitude: 1.3592, longitude: 103.9880},
    "Harrods Hotel (East Coast)": {latitude: 1.3215, longitude: 104.0022},
    "Parkroyal on Pickering": {latitude: 1.2833, longitude: 103.8481},
}

DESTINATION = "Marina Bay Sands" at {1.2873, 103.8605}
```

**Usage:**
```python
from data_generation import generate_passenger_data, get_all_locations
passenger_data = generate_passenger_data()  # Returns pandas DataFrame
locations = get_all_locations()             # Returns dict of coordinates
```

---

### 3. distance_matrix.py
**Purpose:** Calculate distances and travel times  
**Size:** ~100 lines  
**Dependencies:** math  
**Key Functions:** `haversine_distance()`, `road_distance()`, `travel_time_feeder()`, `travel_time_coach()`

**What it does:**
- Calculate great-circle distance between two points (Haversine formula)
- Apply road correction factor (1.15x for Singapore urban routing)
- Calculate feeder travel time (20 km/h average)
- Calculate coach travel time (40 km/h average)
- Generate full distance matrix for all locations

**Algorithms:**
```
Great-circle distance = R × 2 × arcsin(sqrt(sin²(Δlat/2) + cos(lat1) × cos(lat2) × sin²(Δlon/2)))
Road distance = Great-circle distance × 1.15
Feeder time = (distance / 20 km/h) × 60 minutes
Coach time = (distance / 40 km/h) × 60 minutes
```

**Usage:**
```python
from distance_matrix import road_distance, travel_time_feeder, travel_time_coach
dist = road_distance(1.3581, 103.9875, 1.2873, 103.8605)  # Returns 18.59 km
time = travel_time_coach(dist)  # Returns 27.9 minutes
```

---

### 4. rules_engine.py
**Purpose:** Final pickup hotel selection  
**Size:** ~120 lines  
**Dependencies:** pandas  
**Key Functions:** `select_final_pickup_hotel()`, `validate_eligible_hotels()`, `categorize_hotels()`

**What it does:**
- Filter hotels eligible for final pickup (>= 13 passengers)
- Select highest passenger count hotel as final pickup
- Validate selection against constraints
- Categorize remaining hotels by role

**Rules Enforced:**
1. Only hotels with >= 13 passengers eligible
2. Select highest passenger count
3. All feeder vans must converge at this ONE hotel
4. Coach visits only this hotel before destination

**Usage:**
```python
from rules_engine import select_final_pickup_hotel
final_hotel, count = select_final_pickup_hotel(passenger_data)
# Returns: ("Changi Airport Hotel", 51)
```

---

### 5. feeder_routing.py
**Purpose:** CVRP solver for feeder van routes  
**Size:** ~220 lines  
**Dependencies:** distance_matrix  
**Key Class:** `FeederVan`  
**Key Function:** `route_feeder_vans()`

**What it does:**
- Implement greedy nearest-neighbor algorithm
- Create feeder van objects with capacity constraints
- Route vans from hotels to final pickup hotel
- Minimize distance and travel time
- Track passengers, capacity, routes

**Algorithm:**
```
For each unrouted hotel with passengers:
  1. Create new feeder van (capacity 13)
  2. Load passengers from current hotel
  3. Find nearest unrouted hotel that fits
  4. Add to van and repeat
  5. When full or no feasible hotels:
     - Route to final pickup hotel
     - Mark passengers as routed
  6. Continue until all routed
```

**FeederVan Class:**
```python
class FeederVan:
    van_id: str              # "Feeder_1", "Feeder_2", etc.
    capacity: int            # 13 passengers max
    route: list              # [hotel1, hotel2, ..., final_pickup]
    passengers: int          # Total passengers in van
    distance_km: float       # Total distance traveled
    time_minutes: float      # Total time spent
```

**Usage:**
```python
from feeder_routing import route_feeder_vans
results, summary = route_feeder_vans(passenger_data, locations, final_hotel, max_vans=3)
# results = {"Feeder_1": {...}, "Feeder_2": {...}, "Feeder_3": {...}}
# summary = {"num_vans": 3, "total_passengers": 39, "total_distance_km": 40.85, ...}
```

---

### 6. coach_routing.py
**Purpose:** Coach bus distribution (trivial routing)  
**Size:** ~150 lines  
**Dependencies:** distance_matrix, math  
**Key Class:** `CoachBus`  
**Key Function:** `route_coach_buses()`

**What it does:**
- Calculate required number of coaches (ceil(passengers / 45))
- Distribute passengers evenly across coaches
- All coaches follow same route (final_pickup → destination)
- Track load factors and costs

**CoachBus Class:**
```python
class CoachBus:
    coach_id: str            # "Coach_1", "Coach_2"
    capacity: int            # 45 passengers max
    passengers: int          # Loaded passenger count
    distance_km: float       # Distance per coach
    time_minutes: float      # Time per coach
    load_factor: float       # Utilization percentage
```

**Distribution Logic:**
```
base_load = 90 ÷ 2 = 45
remainder = 90 % 2 = 0
loads = [45, 45]  # Even distribution
```

**Usage:**
```python
from coach_routing import route_coach_buses
results, summary = route_coach_buses(total_passengers, locations, final_hotel)
# results = {"Coach_1": {...}, "Coach_2": {...}}
# summary = {"num_coaches": 2, "total_passengers": 90, ...}
```

---

### 7. cost_model.py
**Purpose:** Fuel and maintenance cost calculation  
**Size:** ~180 lines  
**Dependencies:** None (pure calculation)  
**Key Class:** `CostModel`  
**Key Function:** `calculate_total_cost()`

**What it does:**
- Calculate fuel consumption and cost for feeders and coaches
- Calculate maintenance costs based on distance
- Aggregate system costs
- Calculate cost per passenger

**CostModel Parameters:**
```python
CostModel(
    fuel_price_sgd=1.80,              # SGD/liter (2026 Singapore price)
    feeder_mileage=12,                # km/liter
    coach_mileage=4,                  # km/liter
    feeder_maintenance_rate=0.15,     # SGD/km
    coach_maintenance_rate=0.25       # SGD/km
)
```

**Cost Formulas:**
```
fuel_cost = (distance / mileage) × fuel_price
maintenance_cost = distance × maintenance_rate
total_cost = fuel_cost + maintenance_cost
cost_per_passenger = total_cost / 90
```

**Usage:**
```python
from cost_model import CostModel
cost_model = CostModel()
costs = cost_model.calculate_total_cost(feeder_results, coach_results)
# costs = {
#   "feeder_costs": {...},
#   "coach_costs": {...},
#   "summary": {
#     "total_feeder_cost_sgd": 12.25,
#     "total_coach_cost_sgd": 26.02,
#     "total_cost_sgd": 38.27,
#     "cost_per_passenger_sgd": 0.43
#   }
# }
```

---

### 8. validation.py
**Purpose:** Fail-fast constraint validation  
**Size:** ~200 lines  
**Dependencies:** None  
**Key Functions:** 
- `validate_total_passengers()`
- `validate_feeder_capacity()`
- `validate_coach_capacity()`
- `validate_coach_route_simplicity()`
- `validate_feeder_no_destination()`
- `validate_distance_relationship()`
- `validate_no_passenger_duplication()`
- `validate_summary_values_calculated()`
- `validate_time_constraints()`
- `validate_all()` (runs all checks)

**What it does:**
- Check 1: Total passengers = 90
- Check 2: No feeder > 13 passengers
- Check 3: No coach > 45 passengers
- Check 4: Coach only visits final pickup hotel
- Check 5: Feeders never visit destination
- Check 6: All distances are valid (>0)
- Check 7: No passenger duplication
- Check 8: Costs calculated (not hardcoded)
- Check 9: Feeders arrive before 09:00 AM

**Usage:**
```python
from validation import validate_all
try:
    validate_all(passenger_data, feeder_results, feeder_summary, 
                coach_results, coach_summary, costs, final_hotel)
    print("All validation checks passed!")
except AssertionError as e:
    print(f"Validation failed: {e}")
```

---

### 9. visualization.py
**Purpose:** Route map visualization  
**Size:** ~150 lines  
**Dependencies:** folium  
**Key Functions:** `create_route_map()`, `create_simple_text_visualization()`

**What it does:**
- Create interactive HTML map with folium
- Mark hotels (blue), final pickup (orange), destination (green)
- Draw feeder routes in different colors
- Draw coach route with direction indicators
- Add legend and interactive controls
- Generate text-based route summary

**Map Features:**
- Zoom/pan controls
- Hover tooltips
- Click popups with route info
- Color-coded routes
- Responsive legend

**Usage:**
```python
from visualization import create_route_map, create_simple_text_visualization
create_route_map(passenger_data, locations, feeder_results, 
                coach_results, final_pickup_hotel, output_file="route_map.html")
create_simple_text_visualization(passenger_data, locations, 
                               feeder_results, coach_results, final_pickup_hotel)
```

**Output:**
- `route_map.html`: Interactive map (open in browser)
- Console text: Route summary with ASCII art formatting

---

## Documentation Files

### README.md
Complete project documentation including:
- Overview and problem context
- Two-stage architecture
- Access and pickup rules
- Time constraints
- Cost and fuel model
- Validation rules
- Project structure
- File descriptions
- Real-world applicability
- Performance summary
- Future enhancements

### IMPLEMENTATION_SUMMARY.md
Technical implementation details:
- Project status and overview
- Architecture and design
- File structure and responsibilities
- Implementation details for each module
- Performance metrics
- Real-world applicability
- Validation summary
- Code quality notes
- Testing information
- Deliverables summary

### QUICK_START.md
Quick start and troubleshooting:
- Setup and execution
- Expected output samples
- Understanding the routes
- File descriptions
- Customization examples
- Troubleshooting guide
- Advanced usage
- Algorithm explanations
- Validation rules explained
- Cost breakdown formula
- FAQs

---

## Generated Outputs

### route_map.html
**Purpose:** Interactive visualization of optimized routes  
**Size:** ~50 KB  
**Format:** HTML5 with embedded JavaScript (folium)  
**Requires:** Web browser to view

**Contents:**
- Map centered on Singapore (zoom 12)
- Hotel markers with passenger counts
- Final pickup hotel highlighted (orange)
- Destination marker (green)
- Feeder routes (red, purple, brown)
- Coach route (dark blue)
- Interactive controls (zoom, pan, layer toggle)
- Responsive legend

**How to Use:**
1. Run `python main.py`
2. Open `route_map.html` in web browser
3. Hover over markers for details
4. Click for more information
5. Use zoom/pan controls

---

## Module Dependencies

```
main.py
├── data_generation.py
├── distance_matrix.py
├── rules_engine.py
├── feeder_routing.py
│   └── distance_matrix.py
├── coach_routing.py
│   └── distance_matrix.py
├── cost_model.py
├── validation.py
└── visualization.py
    └── folium

External Dependencies:
├── pandas (data_generation, rules_engine)
├── folium (visualization)
└── Standard Library (math, datetime, sys, etc.)
```

---

## Execution Flow

```
START
  ↓
main.py
  ├─→ STAGE 0: Load data_generation.py
  │   Returns: passenger_data (DataFrame), locations (dict)
  │
  ├─→ STAGE 1: Run rules_engine.py
  │   Input: passenger_data
  │   Returns: final_pickup_hotel (str)
  │
  ├─→ STAGE 2: Run feeder_routing.py
  │   Input: passenger_data, locations, final_pickup_hotel
  │   Returns: feeder_results (dict), feeder_summary (dict)
  │
  ├─→ STAGE 3: Run coach_routing.py
  │   Input: total_passengers, locations, final_pickup_hotel
  │   Returns: coach_results (dict), coach_summary (dict)
  │
  ├─→ STAGE 4: Run cost_model.py
  │   Input: feeder_results, coach_results
  │   Returns: costs (dict with fuel + maintenance breakdown)
  │
  ├─→ STAGE 5: Run validation.py
  │   Input: All results and summary data
  │   Output: Pass/Fail with error messages
  │
  ├─→ STAGE 6: Calculate system timing
  │   Input: feeder_summary, coach_summary
  │   Output: Timeline and buffer analysis
  │
  ├─→ STAGE 7: Run visualization.py
  │   Input: All results
  │   Output: route_map.html + text visualization
  │
  ├─→ Print 7-stage optimization report
  │
END
```

---

## Data Flow Diagram

```
passenger_data (DataFrame)
├── Columns: [date, pickup_location, dropoff_location, number_of_passengers]
└── 5 rows (one per hotel)
    ↓
rules_engine.py
    ↓
final_pickup_hotel (str)
    ├─→ feeder_routing.py (3 routes) + coach_routing.py (2 buses)
    │
locations (dict)
├── {hotel_name: {latitude, longitude}, ...}
└── distance_matrix.py → distances and times
    ↓
feeder_results (dict of FeederVan objects)
coach_results (dict of CoachBus objects)
    ↓
cost_model.py
    ↓
costs (dict with fuel, maintenance, total)
    ↓
validation.py (9 checks)
    ↓
visualization.py
    ├── route_map.html
    └── text output

Final Output: Comprehensive 7-stage report
```

---

## File Sizes

| File | Lines | Size | Purpose |
|------|-------|------|---------|
| main.py | 360 | 12 KB | Pipeline orchestration |
| data_generation.py | 80 | 3 KB | Data creation |
| distance_matrix.py | 100 | 4 KB | Distance calculations |
| rules_engine.py | 120 | 5 KB | Pickup selection |
| feeder_routing.py | 220 | 9 KB | CVRP solver |
| coach_routing.py | 150 | 6 KB | Coach distribution |
| cost_model.py | 180 | 7 KB | Cost calculations |
| validation.py | 200 | 8 KB | Validation checks |
| visualization.py | 150 | 6 KB | Map generation |
| README.md | 250+ | 20 KB | Documentation |
| IMPLEMENTATION_SUMMARY.md | 300+ | 30 KB | Technical details |
| QUICK_START.md | 400+ | 35 KB | Quick start guide |
| **Total Code** | **1,540** | **60 KB** | **All modules** |

---

## How to Extend

### Add New Hotel

1. Edit `data_generation.py`:
```python
HOTELS["New Hotel"] = {
    "code": "NHT",
    "latitude": 1.2345,
    "longitude": 103.4567
}
```

2. Update `generate_passenger_data()`:
```python
"number_of_passengers": [..., NEW_COUNT]
```

3. Run: `python main.py`

### Add New Validation Check

1. Edit `validation.py`:
```python
def validate_new_rule(data):
    assert condition, "Error message"

def validate_all(...):
    ...
    validate_new_rule(data)
    print("  [OK] New rule validated")
```

### Add New Cost Factor

1. Edit `cost_model.py`:
```python
class CostModel:
    def __init__(self, ..., new_factor=VALUE):
        self.new_factor = new_factor
    
    def calculate_new_cost(self):
        return self.new_factor * distance
```

2. Update `calculate_total_cost()` to include new cost

3. Run: `python main.py`

---

**Document Version:** 1.0  
**Last Updated:** 2026-01-20  
**Status:** Complete & Accurate ✓
