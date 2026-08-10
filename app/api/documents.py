from fastapi import APIRouter, UploadFile, File
from pydantic import BaseModel
import os
from PyPDF2 import PdfReader

from app.services.rag import add_documents, search

router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


class ChatRequest(BaseModel):
    query: str


# ✅ Upload API
@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):

    if not file.filename.endswith(".pdf"):
        return {"error": "Only PDF files are allowed"}

    file_path = os.path.join(UPLOAD_FOLDER, file.filename)

    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)

    text = ""
    try:
        reader = PdfReader(file_path)
        for page in reader.pages:
            text += page.extract_text() or ""
    except Exception as e:
        return {"error": str(e)}

    if text.strip():
        add_documents(text)
    else:
        return {"error": "No readable text found"}

    return {
        "status": "success",
        "filename": file.filename,
        "preview": text[:200]
    }


# ✅ Chat API (FAST + NO HANGING)
@router.post("/chat")
def chat(request: ChatRequest):
    try:
        results = search(request.query)

        # ✅ Simple clean response (NO LLM → no hanging)
        answer = "\n".join(results) if results else "No relevant info found in document."

        return {
            "question": request.query,
            "answer": answer
        }

    except Exception as e:
        return {"error": str(e)}