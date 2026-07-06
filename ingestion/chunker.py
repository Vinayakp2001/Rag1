import uuid
from langchain_text_splitters import RecursiveCharacterTextSplitter
from models import Document


class Chunker:
    def __init__(self, chunk_size: int = 512, chunk_overlap: int = 50):
        self._splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
        )

    def chunk(self, documents: list[Document]) -> list[Document]:
        chunks = []
        for doc in documents:
            texts = self._splitter.split_text(doc.content)
            for i, text in enumerate(texts):
                chunks.append(Document(
                    doc_id=str(uuid.uuid4()),
                    content=text,
                    source=doc.source,
                    doc_type=doc.doc_type,
                    metadata={**doc.metadata, "chunk_index": i, "parent_doc_id": doc.doc_id},
                    allowed_roles=doc.allowed_roles,
                ))
        return chunks
