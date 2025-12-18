from sqlalchemy.ext.asyncio import AsyncSession
from ..repositories.user_repo import UserRepository
from ..models.user import User
from pinecone import Pinecone
from ..config import get_settings
from langchain_openai import OpenAIEmbeddings
from sentence_transformers import SentenceTransformer  # Fallback
from openai import APIError, AuthenticationError, RateLimitError
import torch
import structlog

logger = structlog.get_logger()
settings = get_settings()
pc = Pinecone(api_key=settings.PINECONE_API_KEY)
index = pc.Index(settings.PINECONE_INDEX_NAME)

def get_embeddings():
    device = "cuda" if settings.USE_CUDA and torch.cuda.is_available() else "cpu"
    try:
        return OpenAIEmbeddings(model="text-embedding-ada-002")
    except (APIError, AuthenticationError, RateLimitError) as e:
        logger.warning(f"OpenAI embeddings failed: {e}, falling back to local.")
        model = SentenceTransformer('all-MiniLM-L6-v2', device=device)
        return model

embeddings = get_embeddings()

class UserService:
    def __init__(self, session: AsyncSession):
        self.repo = UserRepository(session)

    async def create_user(self, auth0_id: str, profile: dict) -> User:
        user = await self.repo.create(auth0_id, profile)
        # Embed with fallback
        if isinstance(embeddings, OpenAIEmbeddings):
            vector = embeddings.embed_query(str(profile))
        else:  # SentenceTransformer
            vector = embeddings.encode(str(profile)).tolist()
        index.upsert(vectors=[{"id": str(user.id), "values": vector, "metadata": {"auth0_id": auth0_id}}])
        return user