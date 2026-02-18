import os
from dotenv import load_dotenv

load_dotenv()

user = os.getenv("EMAIL_USER")
password = os.getenv("EMAIL_PASS")

print(f"User: '{user}'")
print(f"Pass: '{password}'")
print(f"Pass length: {len(password)}")
print(f"Pass bytes: {password.encode('utf-8')}")
