import os
from models import Document
from ingestion.parsers.pdf_parser import PDFParser
from ingestion.parsers.csv_parser import CSVParser
from ingestion.parsers.json_parser import JSONLogParser

SUPPORTED_EXTENSIONS = {".pdf", ".csv", ".json"}


class FormatDetector:
    def __init__(self):
        self._pdf = PDFParser()
        self._csv = CSVParser()
        self._json = JSONLogParser()

    def parse(self, file_path: str, allowed_roles: list[str]) -> list[Document]:
        ext = os.path.splitext(file_path)[1].lower()
        if ext == ".pdf":
            return self._pdf.parse(file_path, allowed_roles)
        elif ext == ".csv":
            return self._csv.parse(file_path, allowed_roles)
        elif ext == ".json":
            return self._json.parse(file_path, allowed_roles)
        else:
            raise ValueError(
                f"Unsupported file format '{ext}'. "
                f"Supported formats: {', '.join(SUPPORTED_EXTENSIONS)}"
            )
