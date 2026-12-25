from app.auth import create_access_token, verify_access_token

token = create_access_token(1)

print("Generated token:", token)

customer_id = verify_access_token(token)

print("Verified customer ID:", customer_id)