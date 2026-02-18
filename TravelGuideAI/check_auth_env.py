import os
from dotenv import load_dotenv

load_dotenv(override=True)

user = os.getenv("EMAIL_USER")
password = os.getenv("EMAIL_PASS")

print(f"User: '{user}'")
# Mask most of password but show length and first/last chars
masked_pass = f"{password[:2]}...{password[-2:]}" if password and len(password) > 4 else "N/A"
print(f"Pass: '{password}'") 
print(f"Pass Length: {len(password)}")
