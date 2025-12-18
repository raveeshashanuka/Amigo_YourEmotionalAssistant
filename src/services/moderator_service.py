from langchain.tools import Tool
from langchain.agents import create_react_agent
from ..services.matching_service import get_llm

llm = get_llm()

def sentiment_analysis(input: str) -> str:
    # Use LLM for sentiment
    return "positive"  # Placeholder, enhance with LLM call

moderator_tools = [Tool(name="sentiment", func=sentiment_analysis, description="Check sentiment")]

moderator_agent = create_react_agent(llm=llm, tools=moderator_tools)