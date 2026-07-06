class HybridRetriever:
    def __init__(self, collection, top_k: int = 10):
        self._collection = collection
        self._top_k = top_k

    def retrieve(self, query: str) -> dict:
        """
        Semantic search via ChromaDB vector similarity.
        Returns top-K chunks with similarity scores (distances).
        """
        results = self._collection.query(
            query_texts=[query],
            n_results=min(self._top_k, self._collection.count() or 1),
            include=["documents", "metadatas", "distances"],
        )
        return results
