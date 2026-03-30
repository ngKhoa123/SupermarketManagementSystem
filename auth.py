from fastapi import Request, HTTPException, status
from jose import JWTError, jwt
from datetime import datetime, timedelta
from database import get_db
from models import User

# Secret key & algorithm
SECRET_KEY = "a1b2c3d4e5f6g7h8i9j0"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# DB helpers
def get_user(username: str):
    db = next(get_db())  # lấy session từ generator
    try:
        return db.query(User).filter(User.username == username).first()
    finally:
        db.close()

def authenticate_user(username: str, password: str):
    user = get_user(username)
    if not user or user.password != password:
        return False
    return user


# Token creation
def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

# Get user from token in cookie
async def get_current_user(request: Request):
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")

    try:
        scheme, _, param = token.partition(" ")
        if scheme.lower() != "bearer":
            raise HTTPException(status_code=401, detail="Invalid auth scheme")
        payload = jwt.decode(param, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token payload")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = get_user(username)
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user
