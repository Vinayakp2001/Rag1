class ContextAssembler:
    def assemble(self, filtered_results: dict) -> str:
        """
        Deduplicate and rank RBAC-filtered chunks.
        Assemble final context window for LLM prompt.
        """
        documents = filtered_results.get("documents", [[]])[0]
        metadatas = filtered_results.get("metadatas", [[]])[0]

        if not documents:
            return ""

        # Build context with source attribution
        context_parts = []
        for doc, meta in zip(documents, metadatas):
            source = meta.get("source", "unknown")
            doc_type = meta.get("doc_type", "unknown")
            context_parts.append(f"[Source: {source} ({doc_type})]\n{doc}\n")

        return "\n---\n".join(context_parts)
