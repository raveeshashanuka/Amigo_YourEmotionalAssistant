from langchain.agents import create_react_agent
from langchain.tools import Tool
from pinecone import Pinecone
from ..config import get_settings
from typing import Dict
from openai import OpenAI, APIError, AuthenticationError, RateLimitError
from langchain_openai import OpenAI as LangOpenAI
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
from langchain_huggingface import HuggingFaceHub  # For integration
import torch
import structlog
from ..services.user_service import get_embeddings  # Reuse fallback

logger = structlog.get_logger()
settings = get_settings()
pc = Pinecone(api_key=settings.PINECONE_API_KEY)
index = pc.Index(settings.PINECONE_INDEX_NAME)
embeddings = get_embeddings()  # Fallback handled

def get_llm():
    device = "cuda" if settings.USE_CUDA and torch.cuda.is_available() else "cpu"
    try:
        return LangOpenAI()
    except (APIError, AuthenticationError, RateLimitError) as e:
        logger.warning(f"OpenAI LLM failed: {e}, falling back to Gemma.")
        quant_config = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16)
        model = AutoModelForCausalLM.from_pretrained("google/gemma-2-2b-it", quantization_config=quant_config, device_map="auto", token=settings.HF_TOKEN)
        tokenizer = AutoTokenizer.from_pretrained("google/gemma-2-2b-it", token=settings.HF_TOKEN)
        # Wrap in LangChain compatible
        from langchain.llms.huggingface_pipeline import HuggingFacePipeline
        from transformers import pipeline
        pipe = pipeline("text-generation", model=model, tokenizer=tokenizer, max_new_tokens=256, device_map="auto")
        return HuggingFacePipeline(pipeline=pipe)

llm = get_llm()

def pinecone_query(input: str) -> str:
    if isinstance(embeddings, OpenAIEmbeddings):
        vector = embeddings.embed_query(input)
    else:
        vector = embeddings.encode(input).tolist()
    results = index.query(vector=vector, top_k=5, include_metadata=True)
    return str(results)

matching_tools = [Tool(name="pinecone_query", func=pinecone_query, description="Query user matches")]

matching_agent = create_react_agent(llm=llm, tools=matching_tools)