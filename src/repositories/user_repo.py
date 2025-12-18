from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from ..models.user import User
from ..exceptions import UserNotFoundException

class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_auth0_id(self, auth0_id: str) -> User:
        result = await self.session.execute(select(User).where(User.auth0_id == auth0_id))
        user = result.scalar_one_or_none()
        if not user:
            raise UserNotFoundException()
        return user

    async def create(self, auth0_id: str, profile: dict) -> User:
        user = User(auth0_id=auth0_id, profile=profile)
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        return user