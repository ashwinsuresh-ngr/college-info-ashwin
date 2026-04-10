from fastapi import APIRouter, HTTPException, status, Request
from models import RegisterRequest, LoginRequest, TokenResponse
from auth_utils import hash_password, verify_password, create_access_token

router = APIRouter(prefix="/api/auth", tags=["auth"])


def get_db(request: Request):
    return request.app.state.db


@router.post("/register", status_code=201)
def register(body: RegisterRequest, request: Request):
    db = get_db(request)
    if db["users"].find_one({"username": body.username}):
        raise HTTPException(status_code=400, detail="Username already taken")
    db["users"].insert_one({
        "username": body.username,
        "name": body.name,
        "email": body.email,
        "phone": body.phone,
        "password": hash_password(body.password),
        "role": "user",
        "favorites": [],
    })
    return {"message": "User registered successfully"}


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, request: Request):
    db = get_db(request)
    user = db["users"].find_one({"username": body.username})
    if not user or not verify_password(body.password, user["password"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token = create_access_token({"sub": user["username"], "role": user["role"]})
    return {"access_token": token}
