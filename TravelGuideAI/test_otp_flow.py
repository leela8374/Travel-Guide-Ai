from backend.auth import generate_otp, store_otp, send_otp_email, verify_otp, register_user
from backend.db import get_database

def test_otp_flow():
    print("Testing OTP Flow...")
    email = "test@example.com"
    otp = generate_otp()
    print(f"Generated OTP: {otp}")
    
    # Test Store
    if store_otp(email, otp):
        print("OTP Stored successfully.")
    else:
        print("Failed to store OTP.")
        return

    # Test Send (Mock)
    if send_otp_email(email, otp):
        print("OTP Sent successfully (mock).")
    else:
        print("Failed to send OTP.")
        return

    # Test Verify Correct
    if verify_otp(email, otp):
        print("OTP Verified correctly.")
    else:
        print("OTP Verification failed!")
        return

    # Test Verify Incorrect
    if not verify_otp(email, "000000"):
        print("Incorrect OTP rejected correctly.")
    else:
        print("Incorrect OTP accepted! (Error)")
        return
        
    print("OTP Flow Test Passed!")

def test_registration():
    print("\nTesting Registration...")
    username = "testuser_otp"
    email = "test@example.com"
    password = "password123"
    
    # Cleanup previous run
    db = get_database()
    db.users.delete_one({"username": username})
    
    success, message = register_user(username, email, password)
    if success:
        print(f"User registered successfully: {message}")
    else:
        print(f"User registration failed: {message}")

if __name__ == "__main__":
    test_otp_flow()
    test_registration()
