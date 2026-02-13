from app.utils.auth_utils import get_password_hash

try:
    password = "password123"
    print(f"Testing hash for: '{password}' (len: {len(password)})")
    hashed = get_password_hash(password)
    print(f"Success! Hash: {hashed}")
except Exception as e:
    print(f"Error: {e}")
