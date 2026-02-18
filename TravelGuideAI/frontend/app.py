import streamlit as st
import os
from dotenv import load_dotenv
# Load environment variables
load_dotenv(override=True)

# Add parent directory to path to allow imports from backend
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.ai_engine import generate_itinerary
from backend.auth import login_user, register_user, generate_otp, send_otp_email, store_otp, verify_otp, update_password
from backend.maps import get_route, optimize_route
from streamlit_folium import st_folium
import streamlit.components.v1 as components
try:
    from roboflow import Roboflow
except ImportError:
    Roboflow = None

st.set_page_config(page_title="TravelGuideAI", layout="wide")

def local_css(file_name):
    file_path = os.path.join(os.path.dirname(__file__), file_name)
    with open(file_path) as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

local_css("style.css")

# Session State Management
if 'page' not in st.session_state:
    st.session_state['page'] = 'login'
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
if 'username' not in st.session_state:
    st.session_state['username'] = None
if 'email' not in st.session_state:
    st.session_state['email'] = None

def navigate_to(page):
    st.session_state['page'] = page
    st.rerun()

# --- Pages ---

def login_page():
    st.markdown("<h1 style='text-align: center;'>Login</h1>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        
        if st.button("Login", use_container_width=True):
            success, result = login_user(username, password)
            if success:
                st.session_state['logged_in'] = True
                st.session_state['username'] = result['username']
                # Store email safely (handle legacy users who might not have email)
                st.session_state['email'] = result.get('email', 'N/A')
                st.success(f"Welcome back, {result['username']}!")
                navigate_to('home')
            else:
                st.error(result)
        
        st.markdown("---")
        col_reg, col_forgot = st.columns(2)
        with col_reg:
            if st.button("Register", use_container_width=True):
                navigate_to('register')
        with col_forgot:
            if st.button("Forgot Password?", use_container_width=True):
                navigate_to('forgot_password')

def forgot_password_page():
    st.markdown("<h1 style='text-align: center;'>Reset Password</h1>", unsafe_allow_html=True)
    if st.button("Back to Login"):
        navigate_to('login')
        
    # Initialize session state for OTP
    if 'fp_otp_verified' not in st.session_state:
        st.session_state['fp_otp_verified'] = False
    if 'fp_otp_sent' not in st.session_state:
        st.session_state['fp_otp_sent'] = False
    if 'fp_email' not in st.session_state:
        st.session_state['fp_email'] = ""

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        email = st.text_input("Enter your registered email", value=st.session_state['fp_email'])
        
        # Step 1: Send OTP
        if not st.session_state['fp_otp_verified']:
            col_otp1, col_otp2 = st.columns([2, 1])
            with col_otp1:
                otp_input = st.text_input("Enter OTP", key="fp_otp_input")
            with col_otp2:
                st.write("") # Spacer
                st.write("")
                if st.button("Send/Resend OTP", key="fp_send_otp"):
                    if "@" in email and "." in email:
                        otp = generate_otp()
                        if store_otp(email, otp) and send_otp_email(email, otp):
                            st.session_state['fp_otp_sent'] = True
                            st.session_state['fp_email'] = email
                            st.info(f"OTP sent to {email}")
                        else:
                            st.error("Failed to send OTP")
                    else:
                        st.error("Invalid email format")

            if st.session_state['fp_otp_sent']:
                if st.button("Verify OTP", key="fp_verify_otp"):
                    if verify_otp(email, otp_input):
                        st.session_state['fp_otp_verified'] = True
                        st.success("Email verified successfully!")
                        st.rerun()
                    else:
                        st.error("Invalid or expired OTP")
        
        # Step 2: Reset Password
        if st.session_state['fp_otp_verified']:
            st.success(f"Verified email: {email}")
            new_password = st.text_input("New Password", type="password")
            confirm_password = st.text_input("Confirm New Password", type="password")
            
            if st.button("Update Password", type="primary", use_container_width=True):
                if new_password != confirm_password:
                    st.error("Passwords do not match")
                elif len(new_password) < 6:
                    st.error("Password must be at least 6 characters")
                else:
                    success, message = update_password(email, new_password)
                    if success:
                        st.success(message)
                        st.info("Redirecting to login...")
                        st.session_state['fp_otp_verified'] = False
                        st.session_state['fp_otp_sent'] = False
                        st.session_state['fp_email'] = ""
                        navigate_to('login')
                    else:
                        st.error(message)




def register_page():
    st.markdown("<h1 style='text-align: center;'>Register</h1>", unsafe_allow_html=True)
    
    # Initialize session state for OTP
    if 'otp_verified' not in st.session_state:
        st.session_state['otp_verified'] = False
    if 'otp_sent' not in st.session_state:
        st.session_state['otp_sent'] = False
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        username = st.text_input("Username")
        email = st.text_input("Email")
        
        # OTP Section
        if email:
            if not st.session_state['otp_verified']:
                col_otp1, col_otp2 = st.columns([2, 1])
                with col_otp1:
                    otp_input = st.text_input("Enter OTP", key="otp_input")
                with col_otp2:
                    st.write("") # Spacer
                    st.write("")
                    if st.button("Send/Resend OTP"):
                        if "@" in email and "." in email:
                            otp = generate_otp()
                            if store_otp(email, otp) and send_otp_email(email, otp):
                                st.session_state['otp_sent'] = True
                                st.info(f"OTP sent to {email} (Check server logs)")
                            else:
                                st.error("Failed to send OTP")
                        else:
                            st.error("Invalid email format")

                if st.session_state['otp_sent']:
                    if st.button("Verify OTP"):
                        if verify_otp(email, otp_input):
                            st.session_state['otp_verified'] = True
                            st.success("Email verified successfully!")
                            st.rerun()
                        else:
                            st.error("Invalid or expired OTP")
            else:
                st.success(f"Email {email} verified ✓")
        
        password = st.text_input("Password", type="password")
        confirm_password = st.text_input("Confirm Password", type="password")
        
        if st.button("Register", use_container_width=True, disabled=not st.session_state['otp_verified']):
            if not st.session_state['otp_verified']:
                 st.error("Please verify your email first.")
            elif password != confirm_password:
                st.error("Passwords do not match")
            elif len(password) < 6:
                st.error("Password must be at least 6 characters")
            else:
                success, message = register_user(username, email, password)
                if success:
                    st.success(message)
                    st.info("Please login with your new account.")
                    st.session_state['otp_verified'] = False # Reset
                    st.session_state['otp_sent'] = False
                    navigate_to('login')
                else:
                    st.error(message)
        
        st.markdown("---")
        if st.button("Already have an account? Login", use_container_width=True):
            navigate_to('login')

def saved_routes_page():
    st.markdown("<h1 style='text-align: center;'>My Saved Routes</h1>", unsafe_allow_html=True)
    if st.button("← Back to Home"):
        navigate_to('home')
    st.info("Coming soon! You'll be able to save your favorite itineraries here.")

def explore_page():
    st.markdown("<h1 style='text-align: center;'>Explore Destinations</h1>", unsafe_allow_html=True)
    if st.button("← Back to Home"):
        navigate_to('home')
    st.info("Coming soon! Explore popular destinations around the world.")

def shortest_path_page():
    st.markdown("<h1 style='text-align: center;'>Shortest Path Optimizer</h1>", unsafe_allow_html=True)
    if st.button("← Back to Home"):
        navigate_to('home')
    
    col1, col2 = st.columns([1, 2])
    with col1:
        st.subheader("Add Stops")
        if 'stops' not in st.session_state:
            st.session_state['stops'] = []
        
        new_stop = st.text_input("Enter a location")
        if st.button("Add Stop"):
            if new_stop:
                st.session_state['stops'].append(new_stop)
                st.rerun()

        st.write("### Current Stops:")
        for i, stop in enumerate(st.session_state['stops']):
            st.write(f"{i+1}. {stop}")
        
        if st.button("Clear Stops", type="secondary"):
            st.session_state['stops'] = []
            st.rerun()

    with col2:
        if len(st.session_state['stops']) >= 2:
            if st.button("Optimize Route", type="primary"):
                with st.spinner("Calculating optimal path..."):
                     m, msg = optimize_route(st.session_state['stops'])
                     if m:
                         st.session_state['optimized_map'] = m
                         st.success("Route calculated!")
                     else:
                         st.error(f"Error: {msg}")
            
            if 'optimized_map' in st.session_state and st.session_state['optimized_map']:
                components.html(st.session_state['optimized_map']._repr_html_(), height=500)
        else:
            st.info("Add at least 2 stops to calculate a route.")

def find_route_page():
    st.markdown("<h1 style='text-align: center;'>Find Route</h1>", unsafe_allow_html=True)
    if st.button("← Back to Home"):
        navigate_to('home')
    
    col1, col2 = st.columns([1, 2])
    with col1:
        start_loc = st.text_input("Start Location", "New York, NY")
        end_loc = st.text_input("End Location", "Boston, MA")
        
        if st.button("Get Directions", type="primary"):
            if start_loc and end_loc:
                with st.spinner("Finding route..."):
                    m, msg = get_route(start_loc, end_loc)
                    if m:
                        st.session_state['route_map'] = m
                        st.success("Route found! Loading map...")
                    else:
                        st.error(f"Error: {msg}")
    
    with col2:
        if 'route_map' in st.session_state and st.session_state['route_map']:
            # st_folium(st.session_state['route_map'], width=800, height=500, key="route_map_display")
            # Fallback to static HTML if widget fails
            components.html(st.session_state['route_map']._repr_html_(), height=500)



def home_page():
    with st.sidebar:
        st.header(f"Welcome, {st.session_state['username']}")
        
        if st.button("Profile"):
            if 'show_profile' not in st.session_state:
                st.session_state['show_profile'] = True
            else:
                st.session_state['show_profile'] = not st.session_state['show_profile']
        
        if st.button("Logout"):
            st.session_state['logged_in'] = False
            st.session_state['username'] = None
            st.session_state['email'] = None
            st.session_state['page'] = 'login'
            st.rerun()

    if st.session_state.get('show_profile', False):
        st.markdown("""
        <div style='background-color: #262730; padding: 20px; border-radius: 10px; margin-bottom: 20px; border: 1px solid #4e4e4e;'>
            <h3>👤 User Profile</h3>
            <p><strong>Username:</strong> {}</p>
            <p><strong>Email:</strong> {}</p>
        </div>
        """.format(st.session_state['username'], st.session_state.get('email', 'N/A')), unsafe_allow_html=True)
    
    st.markdown("<div class='hero-container'> 🌍Explore World</div>", unsafe_allow_html=True)
    st.markdown("<h1 class='hero-title'>TravelGuideAI</h1>", unsafe_allow_html=True)
    st.markdown("<p class='hero-subtitle'>Discover the world with personalized AI-curated itineraries.</p>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    # Feature Cards Layout
    st.write("")
    
    # Row 1: Core Planning
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🚀 Plan My Trip", use_container_width=True, help="Generate a customized travel itinerary"):
            navigate_to('planner')
    with col2:
        if st.button("📍 Find Route", use_container_width=True, help="Get directions between locations"):
            navigate_to('find_route')

    st.write("") # Spacer

    # Row 2: Additional Tools
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        if st.button("📏 Shortest Path", use_container_width=True):
            navigate_to('shortest_path')
    with col2:
        if st.button(" Saved Routes", use_container_width=True):
            navigate_to('saved')
    with col3:
        if st.button("🌍 Explore", use_container_width=True):
            navigate_to('explore')

def itinerary_page():
    st.markdown(
        "<h1 style='text-align: center;'>Plan Your Journey</h1>",
        unsafe_allow_html=True
    )
    
    if st.button("← Back to Home"):
        navigate_to('home')

    # User Inputs
    col1, col2 = st.columns(2)
    with col1:
        destination = st.text_input("Enter Destination", placeholder="e.g., Kyoto, Paris, Bali")
        days = st.slider("Trip Duration (Days)", 1, 14, 3)
        budget = st.selectbox("Budget", ["Low", "Medium", "High"])

    with col2:
        interests = st.multiselect(
            "Select Interests",
            ["Beach", "Food", "Culture", "Adventure", "Shopping", "Nature", "History", "Relaxation"]
        )

    st.markdown("---")
    
    if st.button("Generate Itinerary", type="primary", use_container_width=True):
        if destination and interests:
            with st.spinner("✈️ AI is crafting your perfect trip..."):
                try:
                    # Call the AI engine to generate the itinerary
                    itinerary = generate_itinerary(destination, days, interests, budget)
                    st.success("Your itinerary is ready!")
                    st.markdown(itinerary)
                except Exception as e:
                    st.error(f"An error occurred: {e}")
        else:
            st.warning("Please fill all required fields to generate your itinerary.")

# --- Main App Control ---

if not st.session_state['logged_in']:
    if st.session_state['page'] == 'register':
        register_page()
    elif st.session_state['page'] == 'forgot_password':
        forgot_password_page()
    else:
        login_page()
else:
    if st.session_state['page'] == 'home':
        home_page()
    elif st.session_state['page'] == 'planner':
        itinerary_page()
    elif st.session_state['page'] == 'saved':
        saved_routes_page()
    elif st.session_state['page'] == 'explore':
        explore_page()
    elif st.session_state['page'] == 'shortest_path':
        shortest_path_page()
    elif st.session_state['page'] == 'find_route':
        find_route_page()
    elif st.session_state['page'] == 'traffic_analysis':
        traffic_analysis_page()
    else:
        home_page()
