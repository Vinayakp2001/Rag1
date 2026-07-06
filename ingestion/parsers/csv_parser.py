import uuid
import pandas as pd
from models import Document


class CSVParser:
    def parse(self, file_path: str, allowed_roles: list[str]) -> list[Document]:
        df = pd.read_csv(file_path)
        docs = []
        columns = list(df.columns)
        for idx, row in df.iterrows():
            parts = [f"{col}: {row[col]}" for col in columns]
            content = " | ".join(parts)
            docs.append(Document(
                doc_id=str(uuid.uuid4()),
                content=content,
                source=file_path,
                doc_type="csv",
                metadata={"row_index": int(idx), "columns": columns},
                allowed_roles=allowed_roles,
            ))
        return docs
