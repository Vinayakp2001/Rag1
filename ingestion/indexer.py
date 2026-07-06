import os
import json
import chromadb
from models import Document


def _get_embedding_function(openai_api_key: str = ""):
    provider = os.environ.get("LLM_PROVIDER", "openai").lower()

    if provider == "ollama":
        # Use Ollama's local embedding model via chromadb's custom embedding function
        from chromadb.utils.embedding_functions import OllamaEmbeddingFunction
        return OllamaEmbeddingFunction(
            url="http://localhost:11434/api/embeddings",
            model_name=os.environ.get("OLLAMA_EMBED_MODEL", "nomic-embed-text"),
        )
    else:
        from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction
        return OpenAIEmbeddingFunction(
            api_key=openai_api_key or os.environ.get("OPENAI_API_KEY", ""),
            model_name="text-embedding-3-small",
        )


class EmbeddingIndexer:
    def __init__(self, openai_api_key: str = "", persist_dir: str = "./chroma_db"):
        self._client = chromadb.PersistentClient(path=persist_dir)
        embed_fn = _get_embedding_function(openai_api_key)
        self._collection = self._client.get_or_create_collection(
            name="enterprise_docs",
            embedding_function=embed_fn,
        )

    def index(self, chunks: list[Document]) -> None:
        if not chunks:
            return
        self._collection.add(
            ids=[c.doc_id for c in chunks],
            documents=[c.content for c in chunks],
            metadatas=[
                {
                    "source": c.source,
                    "doc_type": c.doc_type,
                    "allowed_roles": json.dumps(c.allowed_roles),
                    **{k: str(v) for k, v in c.metadata.items()},
                }
                for c in chunks
            ],
        )

    def get_collection(self):
        return self._collection
