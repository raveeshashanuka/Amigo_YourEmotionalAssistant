import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from ..src.repositories.user_repo import UserRepository

@pytest.mark.asyncio
async def test_create_user(db: AsyncSession):
    repo = UserRepository(db)
    user = await repo.create("test_auth0", {"interests": ["tech"]})
    assert user.id is not None