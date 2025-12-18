# Similar to user_repo, for sessions
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from ..models.session import Session

class SessionRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, user_id: int, mode: str, state: dict) -> Session:
        session = Session(user_id=user_id, mode=mode, state=state)
        self.session.add(session)
        await self.session.commit()
        await self.session.refresh(session)
        return session

    # Add get, update, etc.