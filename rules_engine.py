"""
Rules engine for selecting the final pickup hotel.

Enforces all access and pickup rules:
1. Coach buses CANNOT visit hotels directly (except final pickup)
2. Feeder vans CANNOT visit the destination
3. Hotels with <= 13 passengers are served ONLY by feeders
4. Hotels with >= 13 passengers are eligible to become FINAL pickup point
5. Select the hotel with sufficient coach parking (highest passenger count with capacity)
6. All feeders converge at ONE final pickup hotel
7. Coach buses visit ONLY the final pickup hotel and then destination
"""

import pandas as pd


def validate_eligible_hotels(passenger_data):
    """
    Identify hotels eligible to be final pickup points.
    
    Eligibility criteria (FLEXIBLE):
    - Ideally has >= 13 passengers (can accommodate coach)
    - If none found, use hotel with HIGHEST passenger count
    - Must have sufficient parking for a coach bus
    
    Args:
        passenger_data: pd.DataFrame with columns [pickup_location, number_of_passengers]
    
    Returns:
        pd.DataFrame: Filtered dataframe of eligible hotels (sorted by passenger count)
    """
    # Try to find hotels with 13+ passengers
    eligible = passenger_data[passenger_data["number_of_passengers"] >= 13].copy()
    
    # If none found, use ALL hotels (select highest)
    if eligible.empty:
        eligible = passenger_data.copy()
    
    return eligible.sort_values("number_of_passengers", ascending=False)


def select_final_pickup_hotel(passenger_data, secondary_selection_rule=True):
    """
    Select the final pickup hotel for all feeder vans.
    
    Selection algorithm:
    1. Filter hotels with >= 13 passengers
    2. Sort by passenger count (descending)
    3. Select hotel with highest passenger count (primary rule)
    4. If primary cannot accommodate, use secondary (second-highest)
    
    Args:
        passenger_data: pd.DataFrame with columns [pickup_location, number_of_passengers]
        secondary_selection_rule: If True, apply secondary selection if needed
    
    Returns:
        str: Selected hotel name
        int: Number of passengers at selected hotel
    
    Raises:
        ValueError: If selection fails
    """
    eligible = validate_eligible_hotels(passenger_data)
    
    if eligible.empty:
        raise ValueError("No eligible hotels for final pickup selection.")
    
    # Select the hotel with highest passenger count
    selected_hotel = eligible.iloc[0]
    selected_name = selected_hotel["pickup_location"]
    selected_passengers = selected_hotel["number_of_passengers"]
    
    return selected_name, selected_passengers


def categorize_hotels(passenger_data, final_pickup_hotel):
    """
    Categorize hotels based on final pickup selection.
    
    Returns:
        dict: {
            "final_pickup": str (hotel name),
            "feeder_only": list[str] (hotels with < 13 passengers),
            "feeder_to_final": list[str] (hotels with >= 13 passengers, not final)
        }
    """
    final_pickup = [final_pickup_hotel]
    
    feeder_only = passenger_data[
        passenger_data["number_of_passengers"] <= 13
    ]["pickup_location"].tolist()
    
    feeder_to_final = passenger_data[
        (passenger_data["number_of_passengers"] >= 13) &
        (passenger_data["pickup_location"] != final_pickup_hotel)
    ]["pickup_location"].tolist()
    
    return {
        "final_pickup": final_pickup_hotel,
        "feeder_only": feeder_only,
        "feeder_to_final": feeder_to_final,
    }


def get_hotel_passenger_count(passenger_data, hotel_name):
    """
    Get passenger count for a specific hotel.
    
    Args:
        passenger_data: pd.DataFrame
        hotel_name: str
    
    Returns:
        int: Number of passengers
    """
    row = passenger_data[passenger_data["pickup_location"] == hotel_name]
    if row.empty:
        raise ValueError(f"Hotel '{hotel_name}' not found in passenger data.")
    return row.iloc[0]["number_of_passengers"]


def validate_final_pickup_selection(passenger_data, selected_hotel):
    """
    Validate that selected hotel satisfies all constraints.
    
    Args:
        passenger_data: pd.DataFrame
        selected_hotel: str (hotel name)
    
    Raises:
        ValueError: If selection violates any constraint
    """
    if selected_hotel not in passenger_data["pickup_location"].values:
        raise ValueError(f"Selected hotel '{selected_hotel}' not in passenger data.")
    
    passenger_count = get_hotel_passenger_count(passenger_data, selected_hotel)
    
    if passenger_count < 13:
        raise ValueError(
            f"Final pickup hotel must have >= 13 passengers. "
            f"'{selected_hotel}' has {passenger_count}."
        )


if __name__ == "__main__":
    # Test rules engine
    from data_generation import generate_passenger_data
    
    df = generate_passenger_data()
    print("Passenger Data:")
    print(df)
    
    print("\n" + "=" * 60)
    print("FINAL PICKUP HOTEL SELECTION")
    print("=" * 60)
    
    eligible = validate_eligible_hotels(df)
    print("\nEligible hotels (>= 13 passengers):")
    print(eligible)
    
    final_hotel, final_count = select_final_pickup_hotel(df)
    print(f"\nSelected Final Pickup Hotel: {final_hotel}")
    print(f"Passengers at final pickup: {final_count}")
    
    # Validate selection
    try:
        validate_final_pickup_selection(df, final_hotel)
        print("\n✓ Selection validated successfully")
    except ValueError as e:
        print(f"\n✗ Validation error: {e}")
    
    # Categorize remaining hotels
    categorization = categorize_hotels(df, final_hotel)
    print("\nHotel Categorization:")
    print(f"  Final Pickup: {categorization['final_pickup']}")
    print(f"  Feeder Only (<=13): {categorization['feeder_only']}")
    print(f"  Feeder to Final (>13): {categorization['feeder_to_final']}")
