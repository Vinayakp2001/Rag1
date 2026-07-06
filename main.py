import os
from fastapi import FastAPI
from api.routes import router, init_services

app = FastAPI(title="Enterprise RAG Intelligence System")

@app.on_event("startup")
def startup():
    provider = os.environ.get("LLM_PROVIDER", "openai").lower()

    if provider == "ollama":
        # No API key needed for local Ollama
        print("Using Ollama (local) for LLM and embeddings.")
        init_services(openai_api_key="")
    else:
        openai_api_key = os.environ.get("OPENAI_API_KEY", "")
        if not openai_api_key:
            raise RuntimeError("OPENAI_API_KEY environment variable is not set. "
                               "Set LLM_PROVIDER=ollama to use local models instead.")
        print("Using OpenAI for LLM and embeddings.")
        init_services(openai_api_key=openai_api_key)

app.include_router(router)
