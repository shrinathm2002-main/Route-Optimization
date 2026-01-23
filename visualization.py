"""
Visualization of transport routes on a map.

Creates an interactive map showing:
- Hotel locations (pickup points)
- Marina Bay Sands (destination)
- Feeder van routes (colored paths)
- Coach bus routes (highlighted paths)

Uses folium for interactive map generation.
"""

import folium
from folium import plugins


def create_route_map(
    passenger_data,
    locations,
    feeder_results,
    coach_results,
    final_pickup_hotel,
    feeder_summary=None,
    coach_summary=None,
    system_cost=0.0,
    output_file="route_map.html"
):
    """
    Create an interactive map visualization of routes with summary panel.
    
    Args:
        passenger_data: pd.DataFrame with passenger data
        locations: dict of location -> {latitude, longitude}
        feeder_results: dict from route_feeder_vans()
        coach_results: dict from route_coach_buses()
        final_pickup_hotel: str
        feeder_summary: dict with feeder statistics
        coach_summary: dict with coach statistics
        system_cost: float (total system cost)
        output_file: str (output HTML filename)
    
    Returns:
        folium.Map: The created map object
    """
    
    # Calculate map center
    all_lats = [loc["latitude"] for loc in locations.values()]
    all_lons = [loc["longitude"] for loc in locations.values()]
    center_lat = sum(all_lats) / len(all_lats)
    center_lon = sum(all_lons) / len(all_lons)
    
    # Create map
    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=12,
        tiles="OpenStreetMap"
    )
    
    # Add hotel markers
    for hotel_name, coords in locations.items():
        if hotel_name == "Marina Bay Sands":
            continue  # Add destination separately
        
        # Get passenger count
        pax_row = passenger_data[passenger_data["pickup_location"] == hotel_name]
        pax_count = pax_row["number_of_passengers"].values[0] if not pax_row.empty else 0
        
        # Determine marker color
        if hotel_name == final_pickup_hotel:
            color = "orange"
            icon_text = "FINAL PICKUP"
        else:
            color = "blue"
            icon_text = "HOTEL"
        
        folium.Marker(
            location=[coords["latitude"], coords["longitude"]],
            popup=f"{hotel_name}<br/>Passengers: {pax_count}",
            tooltip=f"{hotel_name} ({pax_count} pax)",
            icon=folium.Icon(color=color, icon="info-sign")
        ).add_to(m)
        
        # Add label
        folium.Marker(
            location=[coords["latitude"], coords["longitude"]],
            popup=f"{hotel_name}",
            icon=folium.DivIcon(html=f'''
                <div style="font-size: 12px; color: black; font-weight: bold;">
                    {hotel_name}<br/>{pax_count} pax
                </div>
            ''')
        ).add_to(m)
    
    # Add destination marker
    dest_coords = locations["Marina Bay Sands"]
    folium.Marker(
        location=[dest_coords["latitude"], dest_coords["longitude"]],
        popup="Marina Bay Sands (Destination)",
        tooltip="Marina Bay Sands",
        icon=folium.Icon(color="green", icon="flag")
    ).add_to(m)
    
    # Add feeder van routes
    colors_feeder = ["red", "purple", "brown", "pink", "gray"]
    for idx, (van_id, van_data) in enumerate(feeder_results.items()):
        route = van_data.get("route", [])
        color = colors_feeder[idx % len(colors_feeder)]
        
        # Draw route
        if route:
            route_coords = []
            for location_name in route:
                if location_name in locations:
                    loc = locations[location_name]
                    route_coords.append([loc["latitude"], loc["longitude"]])
            
            if route_coords:
                folium.PolyLine(
                    route_coords,
                    color=color,
                    weight=2,
                    opacity=0.7,
                    popup=f"{van_id}: {van_data['passengers']} pax, {van_data['distance_km']} km"
                ).add_to(m)
    
    # Add coach route
    if coach_results:
        final_pickup_coords = locations[final_pickup_hotel]
        dest_coords = locations["Marina Bay Sands"]
        
        coach_route = [
            [final_pickup_coords["latitude"], final_pickup_coords["longitude"]],
            [dest_coords["latitude"], dest_coords["longitude"]]
        ]
        
        # Add thicker line for coach route
        total_coach_pax = sum(c["passengers"] for c in coach_results.values())
        folium.PolyLine(
            coach_route,
            color="darkblue",
            weight=4,
            opacity=0.8,
            popup=f"Coach route: {total_coach_pax} pax"
        ).add_to(m)
        
        # Add arrows indicating coach direction
        plugins.AntPath(
            coach_route,
            color="darkblue",
            weight=4,
            opacity=0.8
        ).add_to(m)
    
    # Add legend
    legend_html = '''
    <div style="position: fixed; 
            bottom: 50px; right: 50px; width: 250px; height: 200px; 
            background-color: white; border:2px solid grey; z-index:9999; 
            font-size:14px; padding: 10px">
    
    <p style="margin: 0 0 10px 0; font-weight: bold;">Route Visualization Legend</p>
    
    <p style="margin: 5px 0;">
        <span style="color: blue;">●</span> Hotels (Feeder pickup)
    </p>
    <p style="margin: 5px 0;">
        <span style="color: orange;">●</span> Final Pickup Hotel (All feeders converge here)
    </p>
    <p style="margin: 5px 0;">
        <span style="color: green;">●</span> Marina Bay Sands (Destination)
    </p>
    
    <p style="margin: 10px 0 5px 0; font-weight: bold;">Route Colors:</p>
    <p style="margin: 5px 0;">
        <span style="color: red; font-weight: bold;">━━━</span> Feeder Van Routes
    </p>
    <p style="margin: 5px 0;">
        <span style="color: darkblue; font-weight: bold;">━━━</span> Coach Bus Route
    </p>
    </div>
    '''
    
    m.get_root().html.add_child(folium.Element(legend_html))
    
    # Save map
    m.save(output_file)
    print(f"Map saved to {output_file}")
    
    # Add summary panel to the saved HTML
    if feeder_summary and coach_summary:
        _add_summary_to_map(output_file, feeder_summary, coach_summary, system_cost)
    
    return m


def _add_summary_to_map(map_file, feeder_summary, coach_summary, system_cost):
    """
    Add a summary panel to the saved map HTML file.
    
    Args:
        map_file: str (path to the saved map HTML)
        feeder_summary: dict with feeder statistics
        coach_summary: dict with coach statistics
        system_cost: float (total system cost in SGD)
    """
    # Read the saved map
    with open(map_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Calculate totals
    total_feeder_dist = feeder_summary.get('total_distance_km', 0)
    total_coach_dist = coach_summary.get('total_distance_km', 0)
    total_dist = total_feeder_dist + total_coach_dist
    feeder_time = feeder_summary.get('max_arrival_time_minutes', 0)
    coach_time = coach_summary.get('time_per_coach_minutes', 0)
    
    # Create summary HTML
    summary_html = f'''
    <div style="position: fixed; 
            top: 10px; left: 10px; width: 320px; 
            background-color: white; border: 3px solid #2196F3; z-index: 9998; 
            font-size: 13px; padding: 15px; border-radius: 5px; box-shadow: 0 2px 8px rgba(0,0,0,0.2);">
        
        <h3 style="margin: 0 0 12px 0; color: #2196F3; font-size: 16px; border-bottom: 2px solid #2196F3; padding-bottom: 8px;">
            📊 Journey Summary
        </h3>
        
        <div style="margin-bottom: 10px;">
            <strong>🚐 FEEDER VANS:</strong>
            <div style="background-color: #f5f5f5; padding: 8px; border-radius: 3px; margin-top: 5px;">
                <p style="margin: 3px 0;">Distance: <strong>{total_feeder_dist:.2f} km</strong></p>
                <p style="margin: 3px 0;">Time: <strong>{feeder_time:.1f} min</strong></p>
            </div>
        </div>
        
        <div style="margin-bottom: 10px;">
            <strong>🚌 COACH BUSES:</strong>
            <div style="background-color: #f5f5f5; padding: 8px; border-radius: 3px; margin-top: 5px;">
                <p style="margin: 3px 0;">Distance: <strong>{total_coach_dist:.2f} km</strong></p>
                <p style="margin: 3px 0;">Time: <strong>{coach_time:.1f} min</strong></p>
            </div>
        </div>
        
        <div style="border-top: 2px solid #2196F3; padding-top: 10px; margin-top: 10px;">
            <p style="margin: 5px 0;"><strong>📍 Total Distance:</strong> {total_dist:.2f} km</p>
            <p style="margin: 5px 0;"><strong>💰 Total Cost:</strong> SGD {system_cost:.2f}</p>
            <p style="margin: 5px 0; color: #4CAF50;"><strong>✓ Cost/Passenger:</strong> SGD {system_cost/90:.2f}</p>
        </div>
    </div>
    '''
    
    # Insert summary before </body>
    content = content.replace('</body>', summary_html + '</body>')
    
    # Write back
    with open(map_file, 'w', encoding='utf-8') as f:
        f.write(content)


def create_simple_text_visualization(passenger_data, locations, feeder_results, coach_results, final_pickup_hotel):
    """
    Create a simple text-based visualization of routes.
    
    Args:
        passenger_data: pd.DataFrame
        locations: dict of locations
        feeder_results: dict from feeder routing
        coach_results: dict from coach routing
        final_pickup_hotel: str
    """
    print("\n" + "=" * 80)
    print("ROUTE VISUALIZATION (TEXT FORMAT)")
    print("=" * 80)
    
    print("\nFEEDER VAN ROUTES:")
    print("-" * 80)
    for van_id, van_data in feeder_results.items():
        route_str = " -> ".join(van_data["route"])
        print(f"\n{van_id}:")
        print(f"  Route: {route_str}")
        print(f"  Passengers: {van_data['passengers']}")
        print(f"  Distance: {van_data['distance_km']} km")
        print(f"  Time: {van_data['time_minutes']:.1f} minutes")
    
    print("\n\nCOACH BUS ROUTES:")
    print("-" * 80)
    for coach_id, coach_data in coach_results.items():
        route_str = f"{final_pickup_hotel} -> Marina Bay Sands"
        print(f"\n{coach_id}:")
        print(f"  Route: {route_str}")
        print(f"  Passengers: {coach_data['passengers']}")
        print(f"  Distance: {coach_data['distance_km']} km")
        print(f"  Time: {coach_data['time_minutes']:.1f} minutes")


if __name__ == "__main__":
    from data_generation import generate_passenger_data, get_all_locations
    from rules_engine import select_final_pickup_hotel
    from feeder_routing import route_feeder_vans
    from coach_routing import route_coach_buses
    
    passenger_data = generate_passenger_data()
    locations = get_all_locations()
    final_hotel, _ = select_final_pickup_hotel(passenger_data)
    
    feeder_results, _ = route_feeder_vans(passenger_data, locations, final_hotel)
    total_passengers = passenger_data["number_of_passengers"].sum()
    coach_results, _ = route_coach_buses(total_passengers, locations, final_hotel)
    
    print("Creating map visualization...")
    create_route_map(passenger_data, locations, feeder_results, coach_results, final_hotel)
    
    print("\nCreating text visualization...")
    create_simple_text_visualization(passenger_data, locations, feeder_results, coach_results, final_hotel)
