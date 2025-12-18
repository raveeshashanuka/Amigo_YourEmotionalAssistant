from pydantic import BaseModel

class MCPRequest(BaseModel):
    type: str  # e.g., "match", "chat"
    data: dict

class MCPResponse(BaseModel):
    status: str
    data: dict