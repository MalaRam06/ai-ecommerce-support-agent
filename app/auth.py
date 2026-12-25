from jose import jwt,JWTError
from datetime import datetime,timedelta,timezone

SECRET_KEY = "AI E-commerce Agent Support"
ALGORITHM = "HS256"

def create_access_token(customer_id: int):
    payload = {
        "sub": str(customer_id),
        "exp": datetime.now(timezone.utc) + timedelta(minutes=30)
    }

    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

    return token


def verify_access_token(token: str):
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        customer_id = int(payload["sub"])
        return customer_id

    except (JWTError, ValueError, KeyError):
        return None
