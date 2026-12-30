from io import BytesIO
from pathlib import Path
from uuid import uuid4
import logging

from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pypdf import PdfReader
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import text

from .database import get_db, ROOT
from .schemas import ApplicationInput, ApplicationOut, Dashboard, Status
from . import crud

app = FastAPI(title="CareerTrack API", version="1.0.0")
app.add_middleware(CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500", "http://localhost:5500"],
    allow_methods=["GET","POST","PUT","DELETE"], allow_headers=["*"])
UPLOAD_DIR = ROOT / "uploads" / "resumes"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
MAX_BYTES = 5 * 1024 * 1024
logger = logging.getLogger(__name__)

@app.exception_handler(SQLAlchemyError)
async def database_error(request: Request, exc: SQLAlchemyError):
    logger.error("Database operation failed: %s", type(exc).__name__)
    return JSONResponse(status_code=500, content={"detail": "Database operation failed. Check PostgreSQL and the backend terminal."})

def require_application(db, application_id):
    item = crud.get_one(db, application_id)
    if item is None:
        raise HTTPException(404, "Application not found")
    return item

def remove_file(name):
    if name and Path(name).name == name:
        try:
            (UPLOAD_DIR / name).unlink(missing_ok=True)
        except OSError:
            logger.warning("Could not remove an old upload; manual cleanup may be needed.")

@app.get("/")
def home():
    return {"message": "CareerTrack API", "docs": "/docs"}

@app.get("/health")
def health(db=Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}

@app.post("/applications", status_code=201, response_model=ApplicationOut)
def add_application(data: ApplicationInput, db=Depends(get_db)):
    return crud.create(db, data)

@app.get("/applications", response_model=list[ApplicationOut])
def get_applications(status: Status | None = None, company: str | None = Query(None, max_length=150), db=Depends(get_db)):
    return crud.list_all(db, status, company)

@app.get("/applications/{application_id}", response_model=ApplicationOut)
def get_application(application_id: int, db=Depends(get_db)):
    return require_application(db, application_id)

@app.put("/applications/{application_id}", response_model=ApplicationOut)
def update_application(application_id: int, data: ApplicationInput, db=Depends(get_db)):
    return crud.update(db, require_application(db, application_id), data)

@app.delete("/applications/{application_id}")
def delete_application(application_id: int, db=Depends(get_db)):
    item = require_application(db, application_id)
    old = item.resume_path
    db.delete(item)
    db.commit()
    remove_file(old)
    return {"message": "Application deleted"}

@app.get("/dashboard", response_model=Dashboard)
def dashboard(db=Depends(get_db)):
    return crud.counts(db)

@app.post("/applications/{application_id}/resume", response_model=ApplicationOut)
def upload_resume(application_id: int, file: UploadFile = File(...), db=Depends(get_db)):
    item = require_application(db, application_id)
    original = Path((file.filename or "").replace("\\", "/")).name
    if not original.lower().endswith(".pdf") or file.content_type != "application/pdf":
        raise HTTPException(400, "Only PDF resumes are allowed")
    if len(original) > 255:
        raise HTTPException(400, "Filename is too long")
    try:
        content = file.file.read(MAX_BYTES + 1)
    finally:
        file.file.close()
    if len(content) > MAX_BYTES:
        raise HTTPException(400, "Resume must be 5 MB or smaller")
    if not content.startswith(b"%PDF-"):
        raise HTTPException(400, "Invalid PDF file")
    try:
        reader = PdfReader(BytesIO(content), strict=True)
        if reader.is_encrypted or not len(reader.pages):
            raise ValueError("Encrypted or empty PDF")
    except Exception:
        raise HTTPException(400, "PDF is corrupt, encrypted or empty")
    old = item.resume_path
    new = uuid4().hex + ".pdf"
    try:
        (UPLOAD_DIR / new).write_bytes(content)
        item.resume_path, item.resume_name = new, original
        db.commit()
    except Exception:
        db.rollback()
        remove_file(new)
        raise
    remove_file(old)
    db.refresh(item)
    return item

@app.get("/applications/{application_id}/resume")
def view_resume(application_id: int, db=Depends(get_db)):
    item = require_application(db, application_id)
    path = UPLOAD_DIR / (item.resume_path or "")
    if not item.resume_path or not path.is_file():
        raise HTTPException(404, "Resume not found")
    return FileResponse(path, media_type="application/pdf", filename=item.resume_name,
                        content_disposition_type="inline",
                        headers={"X-Content-Type-Options": "nosniff"})
