from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, EmailStr
from ..database import supabase
from ..models import User
from ..utils.auth_utils import get_password_hash, verify_password, create_access_token
import uuid
from datetime import datetime

router = APIRouter(prefix="/api/auth", tags=["Auth"])

class SignupRequest(BaseModel):
    fullName: str
    email: EmailStr
    password: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class AuthResponse(BaseModel):
    id: str
    fullName: str
    email: str
    token: str

@router.post("/signup", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def signup(user_data: SignupRequest):
    # Check if user exists
    existing_user_response = supabase.table("User").select("*").eq("email", user_data.email).execute()
    
    if existing_user_response.data and len(existing_user_response.data) > 0:
        raise HTTPException(status_code=400, detail="User already exists")

    # Create new user
    hashed_password = get_password_hash(user_data.password)
    
    # Prepare data for insertion
    # Note: We need to handle ID generation if Supabase table doesn't auto-gen UUID
    # Assuming Prisma default(cuid()) or uuid() was used. 
    # Let's generate a UUID here to be safe and consistent with typical Python usage
    # or let Supabase handle it if the column is configured as identity.
    # Given the previous schema had `id String @id @default(cuid())`, we should probably generate one.
    # However, standard UUIDs are better for Postgres.
    
    new_user_data = {
        "id": str(uuid.uuid4()), # Generating client-side ID for compatibility
        "fullName": user_data.fullName,
        "email": user_data.email,
        "passwordHash": hashed_password,
        "subscriptionStatus": "inactive",
        "createdAt": datetime.utcnow().isoformat(),
        "updatedAt": datetime.utcnow().isoformat()
    }
    
    insert_response = supabase.table("User").insert(new_user_data).execute()
    
    if not insert_response.data:
        raise HTTPException(status_code=500, detail="Failed to create user")
        
    created_user = insert_response.data[0]
    token = create_access_token(data={"id": created_user["id"]})

    return {
        "id": created_user["id"],
        "fullName": created_user["fullName"],
        "email": created_user["email"],
        "token": token
    }

@router.post("/login", response_model=AuthResponse)
async def login(user_data: LoginRequest):
    # Fetch user
    response = supabase.table("User").select("*").eq("email", user_data.email).execute()
    
    if not response.data or len(response.data) == 0:
        raise HTTPException(status_code=401, detail="Invalid email or password")
        
    user = response.data[0]

    if not user.get("passwordHash") or not verify_password(user_data.password, user["passwordHash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token(data={"id": user["id"]})

    return {
        "id": user["id"],
        "fullName": user["fullName"],
        "email": user["email"],
        "token": token
    }
