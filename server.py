import os
import shutil
from typing import List
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from rag_core import LocalRAG

app = FastAPI(title="Local RAG API")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify the frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global RAG instance
rag_system = None
UPLOAD_DIR = "uploaded_documents"

class QueryRequest(BaseModel):
    query: str

@app.on_event("startup")
async def startup_event():
    global rag_system
    # Ensure upload directory exists
    if not os.path.exists(UPLOAD_DIR):
        os.makedirs(UPLOAD_DIR)
    
    # Initialize RAG
    # This might take time to download the model on first run
    print("Initializing RAG system...")
    rag_system = LocalRAG()
    print("RAG system ready.")

@app.post("/upload")
async def upload_documents(files: List[UploadFile] = File(...)):
    global rag_system
    if not rag_system:
        raise HTTPException(status_code=503, detail="RAG system not initialized")
    
    saved_paths = []
    
    for file in files:
        file_path = os.path.join(UPLOAD_DIR, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        saved_paths.append(file_path)
    
    # Ingest documents
    try:
        rag_system.ingest_documents(saved_paths)
        return {
            "message": f"Successfully processed {len(saved_paths)} files.",
            "files": [f.filename for f in files],
            "total_chunks": len(rag_system.engine.chunk_store)
        }
    except Exception as e:
        # Cleanup if needed?
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/query")
async def query_rag(request: QueryRequest):
    global rag_system
    if not rag_system:
        raise HTTPException(status_code=503, detail="RAG system not initialized")
    
    if not request.query:
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    
    try:
        response = rag_system.generate_answer(request.query)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/status")
async def get_status():
    global rag_system
    if not rag_system:
        return {"status": "Initializing"}
    
    return {
        "status": "Ready",
        "documents_indexed": len(rag_system.files_processed),
        "total_chunks": len(rag_system.engine.chunk_store)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
