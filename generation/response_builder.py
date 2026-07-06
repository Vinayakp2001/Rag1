from models import Citation, ChunkReference, QueryResponse


class ResponseBuilder:
    def build(self, answer: str, filtered_results: dict) -> QueryResponse:
        ids = filtered_results.get("ids", [[]])[0]
        documents = filtered_results.get("documents", [[]])[0]
        metadatas = filtered_results.get("metadatas", [[]])[0]
        distances = filtered_results.get("distances", [[]])[0]

        citations = []
        chunk_refs = []
        scores = []

        for i, meta in enumerate(metadatas):
            source = meta.get("source", "unknown")
            doc_type = meta.get("doc_type", "unknown")
            excerpt = documents[i][:200] if i < len(documents) else ""
            distance = distances[i] if i < len(distances) else 1.0

            # ChromaDB returns L2 distance; convert to similarity score (0-1)
            score = max(0.0, 1.0 - distance)
            scores.append(score)

            citations.append(Citation(
                source=source,
                doc_type=doc_type,
                excerpt=excerpt,
            ))
            chunk_refs.append(ChunkReference(
                chunk_id=ids[i] if i < len(ids) else "",
                source=source,
                score=round(score, 4),
            ))

        confidence = round(sum(scores) / len(scores), 4) if scores else 0.0

        return QueryResponse(
            answer=answer,
            citations=citations,
            confidence=confidence,
            retrieved_chunks=chunk_refs,
        )
