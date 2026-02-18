import bcrypt
import random
import string
import time
from backend.db import get_database

def hash_password(password):
    """Hash a password for storing."""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt)

def check_password(password, hashed):
    """Check a hashed password."""
    return bcrypt.checkpw(password.encode('utf-8'), hashed)

def generate_otp(length=6):
    """Generate a numeric OTP."""
    return ''.join(random.choices(string.digits, k=length))

import smtplib
import ssl
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv(override=True)

def send_otp_email(email, otp):
    """
    Send OTP via email using smtplib.
    """
    email_sender = os.getenv("EMAIL_USER")
    email_password = os.getenv("EMAIL_PASS")
    
    if not email_sender or not email_password:
        print("Error: Email credentials not found in environment variables.")
        return False
        
    subject = "Welcome to TravelGuideAI - Verify your Email"
    body = f"""Welcome to TravelGuideAI!

Thank you for starting your journey with us. 
To complete your registration, please use the following One-Time Password (OTP) to verify your email address:

{otp}

This code is valid for 5 minutes.

Safe Travels,
The TravelGuideAI Team"""
    
    em = f"Subject: {subject}\n\n{body}"
    
    try:
        context = ssl.create_default_context()
        with smtplib.SMTP_SSL('smtp.gmail.com', 465, context=context) as smtp:
            smtp.login(email_sender, email_password)
            smtp.sendmail(email_sender, email, em)
        print(f"OTP sent to {email}")
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False

def store_otp(email, otp):
    """Store OTP in database with expiration."""
    db = get_database()
    if db is None:
        return False
    
    otp_collection = db["otps"]
    # Upsert: Update if exists, insert if not
    otp_collection.update_one(
        {"email": email},
        {"$set": {"otp": otp, "created_at": time.time()}},
        upsert=True
    )
    return True

def verify_otp(email, user_otp):
    """Verify the provided OTP."""
    db = get_database()
    if db is None:
        return False
    
    otp_collection = db["otps"]
    record = otp_collection.find_one({"email": email})
    
    if not record:
        return False
    
    # Check if OTP matches
    if record["otp"] != user_otp:
        return False
        
    # Check expiration (e.g., 5 minutes = 300 seconds)
    if time.time() - record["created_at"] > 300:
        return False
    
    # Optional: Delete OTP after successful verification
    otp_collection.delete_one({"email": email})
    return True

def register_user(username, email, password):
    """
    Register a new user.
    Returns:
        tuple: (success (bool), message (str))
    """
    db = get_database()
    if db is None:
        return False, "Database connection failed"
    
    users_collection = db["users"]
    
    if users_collection.find_one({"username": username}):
        return False, "Username already exists"
        
    if users_collection.find_one({"email": email}):
        return False, "Email already registered"
    
    hashed_password = hash_password(password)
    
    user_data = {
        "username": username,
        "email": email,
        "password": hashed_password
    }
    
    try:
        users_collection.insert_one(user_data)
        return True, "User created successfully"
    except Exception as e:
        return False, f"Error creating user: {e}"

def login_user(username, password):
    """
    Login a user.
    Returns:
        tuple: (success (bool), message/user (str/dict))
    """
    db = get_database()
    if db is None:
        return False, "Database connection failed"
    
    users_collection = db["users"]
    user = users_collection.find_one({"username": username})
    
    if user and check_password(password, user['password']):
        return True, user
    
    return False, "Invalid username or password"

def update_password(email, new_password):
    """
    Update user password.
    Returns:
        tuple: (success (bool), message (str))
    """
    db = get_database()
    if db is None:
        return False, "Database connection failed"
    
    users_collection = db["users"]
    user = users_collection.find_one({"email": email})
    
    if not user:
        return False, "User not found"
        
    hashed_password = hash_password(new_password)
    
    try:
        users_collection.update_one(
            {"email": email},
            {"$set": {"password": hashed_password}}
        )
        return True, "Password updated successfully"
    except Exception as e:
        return False, f"Error updating password: {e}"
