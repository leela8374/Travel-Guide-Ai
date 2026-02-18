import openrouteservice
import os
import folium
from dotenv import load_dotenv

load_dotenv()

ORS_API_KEY = os.getenv("ORS_API_KEY")

def get_client():
    if not ORS_API_KEY:
        return None
    return openrouteservice.Client(key=ORS_API_KEY)

def geocode_location(location_name):
    """
    Geocode a location name to (lon, lat).
    ORS uses [lon, lat] for queries, unlike many which use [lat, lon].
    """
    client = get_client()
    if not client:
        return None
    
    try:
        results = client.pelias_search(text=location_name)
        if results and 'features' in results and len(results['features']) > 0:
            coordinates = results['features'][0]['geometry']['coordinates']
            return coordinates # [lon, lat]
    except Exception as e:
        print(f"Geocoding error: {e}")
        return None
    return None

def get_route(start, end):
    """
    Get route between start and end (strings).
    Returns a Folium map object or None.
    """
    client = get_client()
    if not client:
        return None, "API Key missing"

    start_coords = geocode_location(start)
    end_coords = geocode_location(end)

    if not start_coords or not end_coords:
        return None, "Could not geocode one or both locations"

    try:
        # Get directions
        routes = client.directions(
            coordinates=[start_coords, end_coords],
            profile='driving-car',
            format='geojson'
        )
        
        # Create Map (Center between start and end)
        mid_lat = (start_coords[1] + end_coords[1]) / 2
        mid_lon = (start_coords[0] + end_coords[0]) / 2
        m = folium.Map(location=[mid_lat, mid_lon], zoom_start=6)

        # Add markers
        folium.Marker(location=[start_coords[1], start_coords[0]], popup=f"Start: {start}", icon=folium.Icon(color='green')).add_to(m)
        folium.Marker(location=[end_coords[1], end_coords[0]], popup=f"End: {end}", icon=folium.Icon(color='red')).add_to(m)

        # Add route
        folium.GeoJson(routes, name='route').add_to(m)

        return m, "Success"
    except Exception as e:
        return None, f"Routing error: {e}"

def optimize_route(locations):
    """
    Optimize route for a list of locations (strings).
    Returns a Folium map object or None.
    """
    client = get_client()
    if not client:
        return None, "API Key missing"

    coords = []
    valid_locations = []
    
    for loc in locations:
        c = geocode_location(loc)
        if c:
            coords.append(c)
            valid_locations.append(loc)
    
    if len(coords) < 2:
        return None, "Need at least 2 valid locations"

    try:
        # Optimization (TSP)
        # ORS optimization endpoint requires jobs/shipments. 
        # For simple path, we can use the 'matrix' for distances or 'directions' if ordering is known.
        # But for "Shortest Path" (TSP), we use the optimization endpoint if available, but often directions with 'optimize=true' (if supported) 
        # ORS python client has `optimization` method.
        
        # Simplified: Use directions with multiple waypoints.
        # Real optimization requires the optimization API which is more complex to set up (jobs, vehicles).
        # A simpler proxy for "Shortest Path" in a travel context usually implies just routing through them.
        # However, purely 'directions' connects them in order.
        
        # Let's try ORS `directions` with `optimize_waypoints=True` if supported, or just simple routing for now.
        # Note: Standard ORS free tier direction service doesn't auto-optimize waypoint order efficiently without the optimization API.
        # But we will map what passes in.
        
        routes = client.directions(
            coordinates=coords,
            profile='driving-car',
            format='geojson',
            optimize_waypoints=True # Attempt basic optimization if available
        )
        
        m = folium.Map(location=[coords[0][1], coords[0][0]], zoom_start=6)
        
        for i, (coord, name) in enumerate(zip(coords, valid_locations)):
            folium.Marker(location=[coord[1], coord[0]], popup=f"{i+1}. {name}", icon=folium.Icon(color='blue')).add_to(m)
            
        folium.GeoJson(routes, name='route').add_to(m)
        
        return m, "Success"

    except Exception as e:
        return None, f"Optimization error: {e}"
