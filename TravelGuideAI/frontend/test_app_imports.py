import sys
import os

# Add parent directory to path to allow imports from backend (simulating app.py)
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

print("Importing backend.auth...")
from backend.auth import login_user, register_user, generate_otp, send_otp_email, store_otp, verify_otp
print("Success.")

print("Importing backend.ai_engine...")
from backend.ai_engine import generate_itinerary
print("Success.")

print("Importing backend.maps...")
from backend.maps import get_route, optimize_route
print("Success.")

print("All imports successful.")
