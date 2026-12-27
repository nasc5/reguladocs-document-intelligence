from __future__ import annotations

import asyncio
import hashlib
import hmac
import os
import sqlite3
import subprocess
import uuid
from contextlib import asynccontextmanager, contextmanager
from io import BytesIO
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, File, Header, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from pypdf import PdfReader

BASE = Path(__file__).resolve().parents[1]
DB_PATH = Path(os.getenv("REGULADOCS_DB", str(BASE / "reguladocs.sqlite3")))
DATABASE_URL = os.getenv("DATABASE_URL", "")
_ENGINE = None
if DATABASE_URL:
    from sqlalchemy import create_engine, text
    _ENGINE = create_engine(DATABASE_URL, pool_pre_ping=True, pool_size=5, max_overflow=10)

class SQLAlchemyAdapter:
    def __init__(self, connection): self.connection=connection
    def execute(self, sql, params=()):
        if isinstance(params, dict): bind=params
        else:
            values=list(params); bind={f"p{i}":v for i,v in enumerate(values)}
            for i in range(len(values)): sql=sql.replace("?",f":p{i}",1)
        return self.connection.execute(text(sql),bind).mappings()
    def executemany(self, sql, rows):
        rows=list(rows)
        if not rows: return None
        bind=[]
        for row in rows:
            values=list(row); item={f"p{i}":v for i,v in enumerate(values)}; statement=sql
            for i in range(len(values)): statement=statement.replace("?",f":p{i}",1)
            bind.append(item)
        values=list(rows[0]); statement=sql
        for i in range(len(values)): statement=statement.replace("?",f":p{i}",1)
        return self.connection.execute(text(statement),bind)
MAX_BYTES = int(os.getenv("MAX_PDF_BYTES", "12000000"))
API_KEY = os.getenv("REGULADOCS_API_KEY", "")
@asynccontextmanager
async def lifespan(app):
    init_db()
    yield

app = FastAPI(title="RegulaDocs API", version="1.0.0", description="Ingestão documental com busca e citações", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=os.getenv("CORS_ORIGINS", "http://127.0.0.1:5173,http://localhost:5173").split(","), allow_credentials=False, allow_methods=["GET", "POST"], allow_headers=["Content-Type", "X-API-Key"])

@contextmanager
def connect():
    if _ENGINE is not None:
        with _ENGINE.begin() as connection:
            yield SQLAlchemyAdapter(connection)
        return
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    try:
        yield con
        con.commit()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()

def init_db():
    if _ENGINE is None:
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        with connect() as con:
            con.execute("CREATE TABLE IF NOT EXISTS documents (id TEXT PRIMARY KEY, filename TEXT NOT NULL, sha256 TEXT UNIQUE NOT NULL, pages INTEGER NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)")
            con.execute("CREATE TABLE IF NOT EXISTS chunks (id INTEGER PRIMARY KEY AUTOINCREMENT, document_id TEXT NOT NULL, page INTEGER NOT NULL, content TEXT NOT NULL, FOREIGN KEY(document_id) REFERENCES documents(id))")
    else:
        from sqlalchemy import text
        with _ENGINE.begin() as con:
            con.execute(text("CREATE TABLE IF NOT EXISTS documents (id TEXT PRIMARY KEY, filename TEXT NOT NULL, sha256 TEXT UNIQUE NOT NULL, pages INTEGER NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)"))
            con.execute(text("CREATE TABLE IF NOT EXISTS chunks (id BIGSERIAL PRIMARY KEY, document_id TEXT NOT NULL REFERENCES documents(id), page INTEGER NOT NULL, content TEXT NOT NULL)"))

def require_key(x_api_key: Annotated[str | None, Header()] = None):
    if not API_KEY:
        raise HTTPException(status_code=503, detail="Autenticação não configurada")
    if not x_api_key or not hmac.compare_digest(x_api_key, API_KEY):
        raise HTTPException(status_code=401, detail="API key ausente ou inválida")

def split_text(text: str, max_chars: int = 850, overlap: int = 120) -> list[str]:
    text = " ".join(text.split())
    if not text: return []
    chunks=[]; start=0
    while start < len(text):
        end=min(start+max_chars, len(text))
        if end < len(text):
            boundary=text.rfind(" ", start, end)
            if boundary > start + max_chars//2: end=boundary
        chunks.append(text[start:end].strip())
        if end == len(text): break
        start=max(end-overlap, start+1)
    return chunks

@app.get("/health")
def health():
    return {"status":"ok", "service":"reguladocs"}

@app.get("/ready")
def readiness():
    try:
        with connect() as con:
            con.execute("SELECT 1").fetchone()
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Storage indisponível") from exc
    return {"status":"ready", "storage":"postgresql" if _ENGINE is not None else "sqlite"}

@app.post("/documents", dependencies=[Depends(require_key)])
async def ingest_document(file: UploadFile = File(...)):  # noqa: B008
    filename = Path(file.filename or "document.pdf").name
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(415, "Somente arquivos PDF são aceitos")
    raw = await file.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES: raise HTTPException(413, f"Arquivo excede {MAX_BYTES} bytes")
    if not raw.startswith(b"%PDF-"): raise HTTPException(415, "Assinatura de PDF inválida")
    digest=hashlib.sha256(raw).hexdigest(); doc_id=str(uuid.uuid4())
    try:
        reader=PdfReader(BytesIO(raw), strict=True); pages=[]
        for page_no, page in enumerate(reader.pages, start=1):
            content=(page.extract_text() or "").strip()
            if not content and os.getenv("ENABLE_OCR", "false").lower() == "true":
                import fitz
                pdf=fitz.open(stream=raw, filetype="pdf")
                pix=pdf[page_no-1].get_pixmap(matrix=fitz.Matrix(2,2), alpha=False)
                proc = await asyncio.to_thread(
                    subprocess.run,
                    ["tesseract", "stdin", "stdout", os.getenv("OCR_LANG", "por")],
                    input=pix.tobytes("png"),
                    capture_output=True,
                    timeout=45,
                    check=False,
                )
                if proc.returncode == 0: content=proc.stdout.decode("utf-8", errors="replace").strip()
            for chunk in split_text(content): pages.append((page_no, chunk))
    except Exception as exc:
        raise HTTPException(422, "Não foi possível interpretar o PDF") from exc
    if not pages: raise HTTPException(422, "PDF sem texto extraível; aplique OCR antes da ingestão")
    try:
        with connect() as con:
            con.execute("INSERT INTO documents(id,filename,sha256,pages) VALUES(?,?,?,?)", (doc_id,filename,digest,len(reader.pages)))
            con.executemany("INSERT INTO chunks(document_id,page,content) VALUES(?,?,?)", [(doc_id,p,c) for p,c in pages])
    except Exception as exc:
        if isinstance(exc, sqlite3.IntegrityError) or "IntegrityError" in type(exc).__name__:
            raise HTTPException(409, "Este documento já foi ingerido (checksum duplicado)") from exc
        raise
    return {"document_id":doc_id,"filename":filename,"pages":len(reader.pages),"chunks":len(pages),"sha256":digest}

class SearchRequest(BaseModel):
    query: str = Field(min_length=3, max_length=500)
    limit: int = Field(default=5, ge=1, le=20)

def score(query: str, content: str) -> float:
    q = {w.lower() for w in query.split() if len(w) > 2}\n    words = [w.lower() for w in content.split()]
    if not q or not words: return 0.0
    hits=sum(1 for w in words if w.strip(".,:;()[]") in q)
    return hits / (len(q) ** 0.5 * (1 + len(words)/180))

@app.post("/search", dependencies=[Depends(require_key)])
def search(body: SearchRequest):
    with connect() as con:
        rows=con.execute("SELECT c.document_id,c.page,c.content,d.filename FROM chunks c JOIN documents d ON d.id=c.document_id").fetchall()
    ranked=[]
    for row in rows:
        s=score(body.query,row["content"])
        if s>0: ranked.append({"document_id":row["document_id"],"filename":row["filename"],"page":row["page"],"score":round(s,5),"excerpt":row["content"]})
    ranked.sort(key=lambda x:x["score"],reverse=True)
    return {"query":body.query,"results":ranked[:body.limit],"method":"lexical_overlap_v1","answer":"A busca retorna evidências; a interpretação deve ser feita a partir dos trechos citados."}

@app.get("/documents", dependencies=[Depends(require_key)])
def list_documents(limit: int = Query(default=50, ge=1, le=200), offset: int = Query(default=0, ge=0, le=1000000)):
    """Lista documentos com paginação estável para evitar respostas sem limite."""
    with connect() as con:
        total=con.execute("SELECT COUNT(*) AS total FROM documents").fetchone()["total"]
        rows=con.execute("SELECT id,filename,sha256,pages,created_at FROM documents ORDER BY created_at DESC, id LIMIT ? OFFSET ?", (limit,offset)).fetchall()
    return {"items":[dict(r) for r in rows],"pagination":{"limit":limit,"offset":offset,"total":total,"has_more":offset+len(rows)<total}}

@app.post("/answer", dependencies=[Depends(require_key)])
async def answer_question(body: SearchRequest):
    result=search(body); evidence=result["results"]
    if not evidence: return {"answer":"Não encontrei evidências nos documentos ingeridos para responder com segurança.","citations":[],"mode":"no_evidence"}
    from projects.reguladocs.app.llm import answer_from_evidence
    generated=await answer_from_evidence(body.query,evidence[:5])
    if generated:
        return {"answer":generated,"citations":[{"filename":x["filename"],"page":x["page"],"document_id":x["document_id"]} for x in evidence[:5]],"mode":"llm_grounded"}
    excerpts=[f"{x['filename']} (p. {x['page']}): {x['excerpt']}" for x in evidence[:3]]
    return {"answer":"Não há provedor de LLM configurado. Evidências localizadas:\n"+"\n".join(excerpts),"citations":[{"filename":x["filename"],"page":x["page"],"document_id":x["document_id"]} for x in evidence[:5]],"mode":"evidence_only"}
