from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from ingest import ingest_document
from retriever import retrieve_context
from llm import generate_answer

app = FastAPI(title="RAG Student Assistant API")

# Allow frontend to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class QuestionRequest(BaseModel):
    question: str

class QuestionResponse(BaseModel):
    answer: str
    sources: list[str]

@app.get("/")
def root():
    return {"status": "RAG Student Assistant running"}

@app.post("/api/upload")
async def upload_notes(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(400, "Only PDF files supported")
    
    content = await file.read()
    chunks = ingest_document(content, file.filename)
    
    return {
        "message": f"Successfully ingested '{file.filename}'",
        "chunks_stored": chunks
    }

@app.post("/api/ask", response_model=QuestionResponse)
async def ask_question(request: QuestionRequest):
    if not request.question.strip():
        raise HTTPException(400, "Question cannot be empty")
    
    # Retrieve relevant context
    context = retrieve_context(request.question, k=5)
    
    if not context:
        return QuestionResponse(
            answer="No notes have been uploaded yet. Please ask your teacher to upload notes first.",
            sources=[]
        )
    
    # Generate answer with LLM
    answer = generate_answer(request.question, context)
    sources = list(set(c["source"] for c in context))
    
    return QuestionResponse(answer=answer, sources=sources)

@app.get("/api/sources")
def list_sources():
    """List all uploaded document names."""
    from langchain_openai import OpenAIEmbeddings
    from langchain_community.vectorstores import Chroma
    import os
    
    try:
        embeddings = OpenAIEmbeddings()
        vs = Chroma(persist_directory=os.getenv("CHROMA_DB_PATH", "./chroma_db"), embedding_function=embeddings)
        data = vs.get()
        sources = list(set(m.get("source", "") for m in data["metadatas"] if m))
        return {"sources": sources}
    except Exception:
        return {"sources": []}