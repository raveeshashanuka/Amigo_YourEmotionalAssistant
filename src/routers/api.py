from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession
from ..dependencies import get_current_user, get_db
from ..services.user_service import UserService
from ..services.orchestrator import orchestrator_graph
from ..schemas.user import UserCreate, UserResponse
from ..schemas.mcp import MCPRequest

router = APIRouter()

@router.post("/users", response_model=UserResponse)
async def create_user(user: UserCreate, current_user=Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = UserService(db)
    return await service.create_user(current_user.sub, user.profile)

@router.post("/match")
async def match(request: MCPRequest, current_user=Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    # Trigger matching agent via orchestrator
    state = {"user_id": current_user.sub, "mode": "match", "input": request.data}
    result = await orchestrator_graph.ainvoke(state)
    return result

@router.websocket("/chat/{session_id}")
async def chat_websocket(websocket: WebSocket, session_id: int, db: AsyncSession = Depends(get_db)):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            # Route to chat agent
            state = {"session_id": session_id, "input": data}
            result = await orchestrator_graph.ainvoke(state)
            await websocket.send_text(result["output"])
    except WebSocketDisconnect:
        pass