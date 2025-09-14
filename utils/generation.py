from langchain_community.chat_models import ChatOllama
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from .config import OLLAMA_MODEL

def create_generation_chain():
    """
    Creates the LangChain chain for generating in-game content.
    """
    
    # This prompt is engineered to make the LLM act as a creative DM's assistant.
    # It takes structured context (lore, character traits, etc.) and a user request.
    prompt_template = """
    You are an expert Dungeon Master's assistant. Your goal is to generate creative, engaging content that is consistent with the established world lore.
    Use the provided context to answer the user's request. Be descriptive and stay in character with the world's tone.

    **CONTEXT:**
    {context}

    **USER'S REQUEST:**
    {request}

    **YOUR CREATIVE RESPONSE:**
    """

    prompt = PromptTemplate(
        input_variables=["context", "request"],
        template=prompt_template,
    )

    # Initialize the Ollama Llama3 model
    llm = ChatOllama(model=OLLAMA_MODEL, temperature=0.7)

    # Create the chain by piping the prompt to the LLM and then to an output parser.
    chain = prompt | llm | StrOutputParser()
    
    return chain