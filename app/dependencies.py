from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
import jwt
from .database import supabase
from .config import settings
from .models import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

async def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])
        user_id: str = payload.get("id")
        if user_id is None:
            raise credentials_exception
    except jwt.PyJWTError:
        raise credentials_exception
        
    # Supabase Query
    response = supabase.table("User").select("*").eq("id", user_id).execute()
    
    if not response.data or len(response.data) == 0:
        raise credentials_exception
        
    # Convert dict to Pydantic model
    user_data = response.data[0]
    # Handle datetime conversion if necessary, though Pydantic is smart
    return User(**user_data)
