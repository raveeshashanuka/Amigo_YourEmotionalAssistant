from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2AuthorizationCodeBearer
from jose import JWTError, jwt
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from .database import get_db
from .config import get_settings

settings = get_settings()

class TokenData(BaseModel):
    sub: str

oauth2_scheme = OAuth2AuthorizationCodeBearer(
    authorizationUrl=f"https://{settings.AUTH0_DOMAIN}/authorize",
    tokenUrl=f"https://{settings.AUTH0_DOMAIN}/oauth/token"
)

async def get_current_user(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)) -> TokenData:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.AUTH0_PUBLIC_KEY, algorithms=settings.AUTH0_ALGORITHMS, audience=settings.AUTH0_AUDIENCE)
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        return TokenData(sub=username)
    except JWTError:
        raise credentials_exception