from pydantic import BaseModel

class SessionState(BaseModel):
    mode: str
    state: dict