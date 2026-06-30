import os
import io
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import SentenceTransformerEmbeddings
from dotenv import load_dotenv

load_dotenv()
CHROMA_PATH = os.getenv("CHROMA_DB_PATH", "./chroma_db")

def get_embeddings():
    return SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")

def extract_text_from_pdf(file_bytes: bytes) -> str:
    reader = PdfReader(io.BytesIO(file_bytes))
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text

def ingest_document(file_bytes: bytes, filename: str) -> int:
    raw_text = extract_text_from_pdf(file_bytes)
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        separators=["\n\n", "\n", ".", " "]
    )
    chunks = splitter.split_text(raw_text)
    metadatas = [{"source": filename, "chunk": i} for i, _ in enumerate(chunks)]
    vectorstore = Chroma(
        persist_directory=CHROMA_PATH,
        embedding_function=get_embeddings()
    )
    vectorstore.add_texts(texts=chunks, metadatas=metadatas)
    return len(chunks)
