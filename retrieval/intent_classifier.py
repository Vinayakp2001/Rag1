import os
import json
from openai import OpenAI

INTENT_PROMPT = """You are a query router for an enterprise RAG system.
Given a user query, classify which data source types are most relevant.
Respond with a JSON object: {{"sources": ["pdf", "csv", "json"], "reasoning": "brief explanation"}}
Only include source types that are relevant. Choose from: pdf, csv, json.

Query: {query}"""


class QueryIntentClassifier:
    def __init__(self, openai_api_key: str = ""):
        provider = os.environ.get("LLM_PROVIDER", "openai").lower()

        if provider == "ollama":
            self._client = OpenAI(
                base_url="http://localhost:11434/v1",
                api_key="ollama",
            )
            self._model = os.environ.get("OLLAMA_MODEL", "llama3.2")
        else:
            self._client = OpenAI(api_key=openai_api_key or os.environ.get("OPENAI_API_KEY", ""))
            self._model = "gpt-4o"

    def classify(self, query: str) -> dict:
        try:
            response = self._client.chat.completions.create(
                model=self._model,
                messages=[{"role": "user", "content": INTENT_PROMPT.format(query=query)}],
                max_tokens=150,
            )
            content = response.choices[0].message.content
            # Extract JSON from response (Ollama may wrap it in markdown)
            start = content.find("{")
            end = content.rfind("}") + 1
            if start != -1 and end > start:
                return json.loads(content[start:end])
        except Exception:
            pass
        # Fallback: search all sources
        return {"sources": ["pdf", "csv", "json"], "reasoning": "fallback to all sources"}
