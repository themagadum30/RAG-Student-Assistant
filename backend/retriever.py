import os
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import SentenceTransformerEmbeddings
from dotenv import load_dotenv

load_dotenv()
CHROMA_PATH = os.getenv("CHROMA_DB_PATH", "./chroma_db")

def get_embeddings():
    return SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")

def retrieve_context(query: str, k: int = 5) -> list[dict]:
    vectorstore = Chroma(
        persist_directory=CHROMA_PATH,
        embedding_function=get_embeddings()
    )
    results = vectorstore.similarity_search_with_score(query, k=k)
    return [
        {"text": doc.page_content, "source": doc.metadata.get("source", ""), "score": score}
        for doc, score in results
    ]
