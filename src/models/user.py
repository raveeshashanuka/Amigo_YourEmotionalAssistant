from sqlalchemy import Column, Integer, String, JSON
from ..database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    auth0_id = Column(String, unique=True, index=True)
    profile = Column(JSON)  # Interests, etc.
    preferences = Column(JSON)