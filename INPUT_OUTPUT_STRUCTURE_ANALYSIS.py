"""
INPUT vs OUTPUT STRUCTURE COMPARISON REPORT

This document shows the structure of input data vs output data
to verify if dates and data formats are different.
"""

# ============================================================================
# INPUT DATA STRUCTURE (From Excel File)
# ============================================================================

INPUT_STRUCTURE = """
FILE: April - test1_or (2).xlsx
RECORDS: 234 booking records
DATE: 2025-04-01 (Single date - ALL records have same date)

FIELDS IN EACH RECORD:
1. Date              : datetime (2025-04-01)
2. agent             : string (JOSCO, PACIFIC TRAILS, etc.)
3. tour              : string (SIC, etc.)
4. guest             : string (Guest name and count)
5. adult             : integer (Number of adults)
6. child             : integer (Number of children)
7. From              : string (Pickup hotel/location)
8. from_lati         : float (Pickup latitude)
9. from_long         : float (Pickup longitude)
10. To               : string (Destination)
11. to_lati          : float (Destination latitude)
12. to_long          : float (Destination longitude)
13. trip_type        : string (pickup trip, etc.)
14. pickup_window    : string (08:00 AM - 08:30 AM, etc.)

EXAMPLE RECORD:
{
    "Date": "2025-04-01",
    "agent": "JOSCO",
    "tour": "SIC",
    "guest": "MR RICHPAL CHOUDHARY X 2",
    "adult": 2,
    "child": 0,
    "From": "Hotel Chancellor",
    "from_lati": 1.3011349,
    "from_long": 103.8421518,
    "To": "bird paradise",
    "to_lati": 1.4071539,
    "to_long": 103.7812684,
    "trip_type": "pickup trip",
    "pickup_window": "08:00 AM - 08:30 AM"
}

STRUCTURE CHARACTERISTICS:
- Granularity: BOOKING/RECORD LEVEL
- One row per booking record
- Multiple records per destination (aggregated later)
- Passenger data separated (adult/child)
- Coordinates provided for all locations
- Time captured as string range "HH:MM AM - HH:MM AM"
- No cost information
- No vehicle information
"""

# ============================================================================
# OUTPUT DATA STRUCTURE (From Optimization)
# ============================================================================

OUTPUT_STRUCTURE = """
SOURCE: Optimization scripts
OUTPUT RECORDS: 37 destination routes (aggregated from 234 input records)
DATE: 2025-04-01 (Same date as input - NO DATE CHANGE)

FIELDS IN EACH OUTPUT RECORD:
1. Destination           : string (city tour, Sentosa, etc.)
2. Passengers            : integer (Total passengers for this route)
3. Pickup_Window         : string (09:45 AM - 10:15 AM, etc.)
4. Pickup_Date           : string (2025-04-01 - SAME AS INPUT)
5. Feeder_Start_Time     : string (09:45 AM)
6. Feeder_Consolidation  : string (10:15 AM)
7. Coach_Departure_Time  : string (10:30 AM)
8. Coach_Arrival_Time    : string (10:59 AM)
9. Consolidation_Point   : string (Hotel Boss, Value hotel thomson, etc.)
10. Feeder_Vans          : integer (Number of feeder vans needed)
11. Coaches              : integer (Number of coaches needed)
12. Feeder_Distance_km   : float (Total feeder route distance)
13. Coach_Distance_km    : float (Coach travel distance)
14. Total_Cost_SGD       : float (Complete route cost)
15. Cost_Per_Pax         : float (Cost per passenger)

EXAMPLE RECORD:
{
    "Destination": "city tour",
    "Passengers": 133,
    "Pickup_Window": "09:45 AM - 10:15 AM",
    "Pickup_Date": "2025-04-01",
    "Feeder_Start_Time": "09:45 AM",
    "Feeder_Consolidation": "10:15 AM",
    "Coach_Departure_Time": "10:30 AM",
    "Coach_Arrival_Time": "10:59 AM",
    "Consolidation_Point": "Hotel Boss",
    "Feeder_Vans": 11,
    "Coaches": 3,
    "Feeder_Distance_km": 16.57,
    "Coach_Distance_km": 14.90,
    "Total_Cost_SGD": 79.45,
    "Cost_Per_Pax": 0.60
}

STRUCTURE CHARACTERISTICS:
- Granularity: ROUTE/DESTINATION LEVEL
- One row per destination (37 rows total)
- All bookings per destination aggregated
- Passengers combined (adult + child)
- Consolidation point identified
- Times calculated (not just ranges)
- Cost information computed
- Vehicle requirements calculated
"""

# ============================================================================
# DATE COMPARISON
# ============================================================================

DATE_COMPARISON = """
QUESTION: Are input and output dates different?

ANSWER: NO - They are the SAME DATE

INPUT DATE:  2025-04-01
OUTPUT DATE: 2025-04-01

EXPLANATION:
- All input records have a single date: April 1, 2025
- The optimization runs for this single date
- Output routes are generated for the same date
- No date transformation or conversion occurs
- No cross-date consolidation (single-day operation)

DATE FIELD IN INPUT:  "Date" column (type: datetime64[us])
DATE FIELD IN OUTPUT: "Pickup_Date" column (type: string)

Both reference: 2025-04-01
"""

# ============================================================================
# STRUCTURE TRANSFORMATION SUMMARY
# ============================================================================

TRANSFORMATION_SUMMARY = """
HOW DATA TRANSFORMS FROM INPUT TO OUTPUT:

STEP 1: INPUT READING
  234 Records loaded from Excel
  Each record: one booking with passenger details
  Date: 2025-04-01 (same for all)

STEP 2: AGGREGATION BY DESTINATION
  Group records by "To" (destination)
  Count total passengers per destination
  Result: 37 unique destinations

STEP 3: FEEDER CONSOLIDATION
  For each destination:
    - Identify pickup hotels (From field)
    - Find largest hotel as consolidation point
    - Calculate distances between hotels
    - Plan feeder routes to consolidation

STEP 4: TIMING CALCULATION
  Extract times from "pickup_window" field
  Feeder start = Window start time (e.g., 09:45 AM)
  Feeder end = Window end time (e.g., 10:15 AM)
  Coach departure = End time + 15 minutes buffer
  Coach arrival = Departure + travel time

STEP 5: VEHICLE CALCULATION
  Feeders needed = ceil(passengers / 13)
  Coaches needed = ceil(passengers / 45)

STEP 6: COST CALCULATION
  Feeder cost = distance × 0.35 × number_of_feeders
  Coach cost = distance × 0.35 × number_of_coaches
  Total cost = Feeder cost + Coach cost

FINAL OUTPUT:
  37 optimized routes
  All for date: 2025-04-01
  With vehicle allocations and costs
"""

# ============================================================================
# FIELD MAPPING COMPARISON
# ============================================================================

FIELD_MAPPING = """
INPUT FIELDS -> OUTPUT FIELDS MAPPING:

INPUT                           OUTPUT                        NOTE
========================================================================
Date                       -->  Pickup_Date              Same value
                                                         No transformation

From                       -->  Consolidation_Point      Derived (largest hotel)
                                                         Not direct mapping

To                         -->  Destination              Direct mapping
                                                         Aggregation point

pickup_window              -->  Feeder_Start_Time        Parsed start time
                                Feeder_Consolidation     Parsed end time
                                Coach_Departure_Time     Calculated
                                Coach_Arrival_Time       Calculated

adult + child              -->  Passengers               Aggregated sum
                                                         Per destination

from_lati + from_long      -->  (used for distances)     Intermediate calc
to_lati + to_long          -->  Coach_Distance_km        Haversine calculation

(not in input)             -->  Feeder_Vans              Calculated
                                Coaches                  Calculated
                                Total_Cost_SGD           Calculated
                                Cost_Per_Pax             Calculated

NO INPUT                   -->  Feeder_Distance_km       Computed
                                Cost calculations        New fields
                                Vehicle allocations      New fields
                                Timing details           Derived
"""

# ============================================================================
# DATA VOLUME COMPARISON
# ============================================================================

VOLUME_COMPARISON = """
DATA VOLUME BEFORE AND AFTER:

INPUT (Excel):
  Records: 234 booking records
  Fields: 14 columns
  Total data points: 234 × 14 = 3,276 cells
  Date range: Single day (2025-04-01)

OUTPUT (Optimization):
  Records: 37 route records
  Fields: 16 columns (more fields with calculated values)
  Total data points: 37 × 16 = 592 cells
  Date range: Single day (2025-04-01)

COMPRESSION RATIO:
  234 input records → 37 output records
  Data reduced to 15.8% (significant aggregation)
  Information density increased (more calculated fields)
"""

# ============================================================================
# SUMMARY ANSWER
# ============================================================================

SUMMARY = """
KEY FINDINGS:

1. DATES - SAME OR DIFFERENT?
   Answer: SAME - Both use 2025-04-01
   - Input date: 2025-04-01 (all 234 records)
   - Output date: 2025-04-01 (37 routes)
   - No date transformation occurs

2. STRUCTURE DIFFERENCES?
   Answer: YES - Structure is different
   - Input: Booking-level (234 records, 14 fields)
   - Output: Route-level (37 records, 16 fields)
   - Transformation: Aggregation + Optimization

3. WHAT CHANGED?
   - Granularity: Individual bookings → Consolidated routes
   - Aggregation: Multiple records → One per destination
   - Calculation: Added vehicle/cost/timing fields
   - Time format: String ranges → Parsed times + calculated times
   - Passenger count: Separated (adult/child) → Combined total

4. WHAT STAYED THE SAME?
   - Date: 2025-04-01 throughout
   - Locations: Same pickup hotels and destinations
   - Pickup windows: Same time windows from input

5. NEW INFORMATION ADDED?
   - Consolidation strategies
   - Vehicle requirements (feeder vans, coaches)
   - Travel times and arrival estimates
   - Cost calculations
   - Load factors
"""

print(__doc__)
print(INPUT_STRUCTURE)
print(OUTPUT_STRUCTURE)
print(DATE_COMPARISON)
print(TRANSFORMATION_SUMMARY)
print(FIELD_MAPPING)
print(VOLUME_COMPARISON)
print(SUMMARY)
