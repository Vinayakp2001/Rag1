import uuid
import json
from models import Document


class JSONLogParser:
    def _flatten(self, obj: dict, prefix: str = "") -> dict:
        items = {}
        for k, v in obj.items():
            key = f"{prefix}.{k}" if prefix else k
            if isinstance(v, dict):
                items.update(self._flatten(v, key))
            else:
                items[key] = v
        return items

    def parse(self, file_path: str, allowed_roles: list[str]) -> list[Document]:
        docs = []
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        entries = data if isinstance(data, list) else [data]
        for entry in entries:
            flat = self._flatten(entry)
            timestamp = flat.get("timestamp", flat.get("time", ""))
            event = flat.get("event", flat.get("message", flat.get("action", "")))
            parts = [f"{k}: {v}" for k, v in flat.items()]
            content = " | ".join(parts)
            docs.append(Document(
                doc_id=str(uuid.uuid4()),
                content=content,
                source=file_path,
                doc_type="json",
                metadata={"timestamp": str(timestamp), "event": str(event)},
                allowed_roles=allowed_roles,
            ))
        return docs
