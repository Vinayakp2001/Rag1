import json
import os
from datetime import datetime, timezone


class AuditLogger:
    def __init__(self, log_path: str = "./audit_log.jsonl"):
        self._log_path = log_path

    def log(
        self,
        user_id: str,
        roles: list[str],
        query: str,
        retrieved_sources: list[str],
        answer: str,
        confidence: float,
    ) -> None:
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "user_id": user_id,
            "roles": roles,
            "query": query,
            "retrieved_sources": retrieved_sources,
            "answer_summary": answer[:200],
            "confidence": confidence,
        }
        with open(self._log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")

    def read(self, limit: int = 100, offset: int = 0) -> list[dict]:
        if not os.path.exists(self._log_path):
            return []
        entries = []
        with open(self._log_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    entries.append(json.loads(line))
        return entries[offset: offset + limit]
