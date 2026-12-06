from pathlib import Path
from langchain_ollama import ChatOllama
import os
from functools import lru_cache
from dotenv import load_dotenv

@lru_cache
def get_llm():
    env_path = Path(__file__).resolve().parent.parent / ".env"
    load_dotenv(env_path)

    llm = ChatOllama(
        model="qwen-agent",
        base_url="http://127.0.0.1:11434",
        temperature=0.1,
        num_ctx=8192,
        num_predict=2048,
        reasoning=False,
        client_kwargs={
            "trust_env": False
        }
    )

    return llm