import json


class RBACFilter:
    def filter(self, results: dict, user_roles: list[str]) -> dict:
        """
        Filter ChromaDB query results to only include chunks
        where the user's role is in allowed_roles.
        Never exposes filtered document names or content.
        """
        ids = results.get("ids", [[]])[0]
        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        filtered_ids, filtered_docs, filtered_meta, filtered_dist = [], [], [], []

        for i, meta in enumerate(metadatas):
            allowed_roles = json.loads(meta.get("allowed_roles", "[]"))
            if any(role in allowed_roles for role in user_roles):
                filtered_ids.append(ids[i])
                filtered_docs.append(documents[i])
                filtered_meta.append(meta)
                filtered_dist.append(distances[i])

        return {
            "ids": [filtered_ids],
            "documents": [filtered_docs],
            "metadatas": [filtered_meta],
            "distances": [filtered_dist],
        }
