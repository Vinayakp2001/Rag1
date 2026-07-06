import uuid
import fitz  # PyMuPDF
from models import Document


class PDFParser:
    def parse(self, file_path: str, allowed_roles: list[str]) -> list[Document]:
        docs = []
        with fitz.open(file_path) as pdf:
            for page_num, page in enumerate(pdf, start=1):
                text = page.get_text().strip()
                if not text:
                    continue
                docs.append(Document(
                    doc_id=str(uuid.uuid4()),
                    content=text,
                    source=file_path,
                    doc_type="pdf",
                    metadata={"page": page_num},
                    allowed_roles=allowed_roles,
                ))
        return docs
