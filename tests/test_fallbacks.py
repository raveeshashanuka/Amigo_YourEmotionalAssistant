import pytest
from ..src.services.matching_service import get_llm, get_embeddings
from ..src.services.call_service import get_tts, get_stt
from unittest.mock import patch

@pytest.mark.asyncio
async def test_llm_fallback():
    with patch('langchain_openai.OpenAI') as mock_openai:
        mock_openai.side_effect = Exception("API fail")
        llm = get_llm()
        assert "gemma" in str(llm).lower()  # Check fallback loaded

# Similar for embeddings, tts, stt