# -----------------------------
# IMPORTS
# -----------------------------
import jwt
import datetime

# -----------------------------
# SECRET KEY (CHANGE IN PROD)
# -----------------------------
SECRET_KEY = "mysecretkey123"

# -----------------------------
# CREATE JWT TOKEN
# -----------------------------
def create_token(username):
    payload = {
        "user": username,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=1)
    }

    token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
    return token


# -----------------------------
# VERIFY JWT TOKEN
# -----------------------------
def verify_token(token):
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return decoded["user"]
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None