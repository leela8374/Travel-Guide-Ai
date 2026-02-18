
import os
from dotenv import load_dotenv
from backend.maps import get_route, geocode_location

# Load env vars
load_dotenv()
print(f"ORS_API_KEY present: {bool(os.getenv('ORS_API_KEY'))}")

# Test Geocoding
print("Testing Geocoding for 'New York, NY'...")
coords = geocode_location("New York, NY")
print("Coords:", coords)

if coords:
    # Test Routing
    print("\nTesting Routing from 'New York, NY' to 'Boston, MA'...")
    m, msg = get_route("New York, NY", "Boston, MA")
    if m:
        print("Map created successfully.")
    else:
        print(f"Map creation failed: {msg}")
else:
    print("Geocoding failed, skipping routing test.")
