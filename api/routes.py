import os
import tempfile
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Query

from models import QueryRequest, QueryResponse
from auth.auth_service import AuthService
from ingestion.format_detector import FormatDetector
from ingestion.chunker import Chunker
from ingestion.indexer import EmbeddingIndexer
from retrieval.retriever import HybridRetriever
from retrieval.rbac_filter import RBACFilter
from retrieval.intent_classifier import QueryIntentClassifier
from retrieval.context_assembler import ContextAssembler
from generation.llm_generator import LLMGenerator
from generation.response_builder import ResponseBuilder
from audit.audit_logger import AuditLogger

router = APIRouter()

# Shared service instances (initialized at app startup via dependency injection)
_services: dict = {}


def init_services(openai_api_key: str = "", persist_dir: str = "./chroma_db"):
    indexer = EmbeddingIndexer(openai_api_key=openai_api_key, persist_dir=persist_dir)
    _services["auth"] = AuthService()
    _services["detector"] = FormatDetector()
    _services["chunker"] = Chunker()
    _services["indexer"] = indexer
    _services["retriever"] = HybridRetriever(collection=indexer.get_collection())
    _services["rbac"] = RBACFilter()
    _services["classifier"] = QueryIntentClassifier(openai_api_key=openai_api_key)
    _services["assembler"] = ContextAssembler()
    _services["generator"] = LLMGenerator(openai_api_key=openai_api_key)
    _services["builder"] = ResponseBuilder()
    _services["audit"] = AuditLogger()


@router.get("/health")
def health():
    return {"status": "ok"}


@router.post("/ingest")
async def ingest(
    file: UploadFile = File(...),
    allowed_roles: str = Form(...),
    token: str = Form(...),
):
    # Require admin role
    _services["auth"].require_role(token, "admin")

    roles = [r.strip() for r in allowed_roles.split(",")]

    # Save upload to temp file
    suffix = os.path.splitext(file.filename)[1]
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name

    try:
        documents = _services["detector"].parse(tmp_path, roles)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        os.unlink(tmp_path)

    chunks = _services["chunker"].chunk(documents)
    _services["indexer"].index(chunks)

    return {"indexed_chunks": len(chunks), "source": file.filename}


@router.post("/query", response_model=QueryResponse)
def query(request: QueryRequest):
    # Auth
    identity = _services["auth"].decode(request.token)
    user_id = identity["user_id"]
    user_roles = identity["roles"]

    # Retrieve
    raw_results = _services["retriever"].retrieve(request.query)

    # RBAC filter
    filtered = _services["rbac"].filter(raw_results, user_roles)

    # Assemble context
    context = _services["assembler"].assemble(filtered)

    # Generate
    answer = _services["generator"].generate(request.query, context)

    # Build response
    response = _services["builder"].build(answer, filtered)

    # Audit
    sources = list({m.get("source", "") for m in (filtered.get("metadatas", [[]])[0])})
    _services["audit"].log(
        user_id=user_id,
        roles=user_roles,
        query=request.query,
        retrieved_sources=sources,
        answer=answer,
        confidence=response.confidence,
    )

    return response


@router.get("/audit-log")
def audit_log(
    token: str = Query(...),
    limit: int = Query(default=50, le=200),
    offset: int = Query(default=0),
):
    _services["auth"].require_role(token, "admin")
    entries = _services["audit"].read(limit=limit, offset=offset)
    return {"entries": entries, "count": len(entries)}
