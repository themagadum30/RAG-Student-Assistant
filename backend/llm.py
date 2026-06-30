import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def generate_answer(question: str, context_chunks: list[dict]) -> str:
    context_text = "\n\n---\n\n".join(
        f"[From: {c['source']}]\n{c['text']}" for c in context_chunks
    )
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": "You are a helpful AI student assistant. Answer using ONLY the provided teacher notes. If the answer is not in the notes, say so clearly. Be concise and educational."},
            {"role": "user", "content": f"Teacher notes:\n{context_text}\n\nQuestion: {question}"}
        ]
    )
    return response.choices[0].message.content
