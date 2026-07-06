import os
from openai import OpenAI

SYSTEM_PROMPT = """You are a secure enterprise knowledge assistant.
Answer the user's question using ONLY the context provided below.
Rules:
- If the context contains the answer, provide it with citations in the format [Source: filename].
- If the context does not contain enough information, respond with exactly: "No information found."
- Do NOT make up or infer information beyond what is in the context.
- Be concise and factual."""

USER_PROMPT_TEMPLATE = """Context:
{context}

Question: {query}

Answer (cite sources using [Source: filename]):"""


class LLMGenerator:
    def __init__(self, openai_api_key: str = "", model: str = ""):
        provider = os.environ.get("LLM_PROVIDER", "openai").lower()

        if provider == "ollama":
            # Ollama exposes an OpenAI-compatible API at localhost:11434
            self._client = OpenAI(
                base_url="http://localhost:11434/v1",
                api_key="ollama",  # required by client but unused by Ollama
            )
            self._model = model or os.environ.get("OLLAMA_MODEL", "llama3.2")
        else:
            self._client = OpenAI(api_key=openai_api_key or os.environ.get("OPENAI_API_KEY", ""))
            self._model = model or "gpt-4o"

    def generate(self, query: str, context: str) -> str:
        if not context.strip():
            return "No information found."

        response = self._client.chat.completions.create(
            model=self._model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": USER_PROMPT_TEMPLATE.format(
                    context=context, query=query
                )},
            ],
            temperature=0.0,
            max_tokens=1024,
        )
        return response.choices[0].message.content.strip()
