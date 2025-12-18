from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
from ..services.matching_service import get_llm  # Reuse

llm = get_llm()

chat_prompt = PromptTemplate.from_template("Moderate this chat: {message}")
chat_chain = LLMChain(llm=llm, prompt=chat_prompt)

async def chat_agent(state: Dict) -> Dict:
    message = state["input"]
    response = await chat_chain.ainvoke({"message": message})
    return {"output": response["text"]}