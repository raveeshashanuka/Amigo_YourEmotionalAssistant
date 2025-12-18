from pydantic import BaseModel

class UserCreate(BaseModel):
    profile: dict  # interests, etc.

class UserResponse(BaseModel):
    id: int
    profile: dict