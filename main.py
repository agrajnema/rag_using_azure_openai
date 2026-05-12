from fastapi import FastAPI
from pydantic import BaseModel
import os
from dotenv import load_dotenv
from azure.search.documents import SearchClient
from azure.core.credentials import AzureKeyCredential
from openai import AzureOpenAI

app = FastAPI()
load_dotenv()

# ---------- CONFIG ----------
SEARCH_ENDPOINT = os.getenv("AZURE_SEARCH_ENDPOINT")
SEARCH_KEY = os.getenv("AZURE_SEARCH_KEY")
INDEX_NAME = os.getenv("AZURE_SEARCH_INDEX")

OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
OPENAI_KEY = os.getenv("AZURE_OPENAI_KEY")
OPENAI_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT")
OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_VERSION")

# ---------- CLIENTS ----------
search_client = SearchClient(
    endpoint=SEARCH_ENDPOINT,
    index_name=INDEX_NAME,
    credential=AzureKeyCredential(SEARCH_KEY)
)

openai_client = AzureOpenAI(
    api_key=OPENAI_KEY,
    api_version=OPENAI_API_VERSION,
    azure_endpoint=OPENAI_ENDPOINT
)

# ---------- MODELS ----------
class SearchRequest(BaseModel):
    query: str

# ---------- HELPERS ----------
def hybrid_search(query: str, top_k: int = 5):
    results = search_client.search(
        search_text=query,
        top=top_k
    )
    chunks = []
    for r in results:
        chunks.append({
            "content": r["content"],
            "title": r["title"],
            "url": r["url"]
        })
    return chunks

def format_sources(chunks, max_sources=2):
    lines = ["Sources:"]
    for c in chunks[:max_sources]:
        lines.append(f"• {c['title']} – {c['url']}")
    return "\n".join(lines)


def should_handoff(chunks):
    return len(chunks) < 2


def generate_answer(query, chunks):
    context = "\n\n".join(
        f"{c['content']}" for c in chunks
    )

    prompt = f"""
You are a customer support assistant.

Use ONLY the information provided in the content below.
If the content contains relevant information, summarise it clearly for the user.
If the content does NOT contain relevant information, say:
"I couldn't find this in our help content."

Do NOT add information that is not present.
Use bullet points or steps where appropriate.

CONTENT:
{context}

QUESTION:
{query}

Answer in bullet points or steps.
"""

    response = openai_client.chat.completions.create(
        model=OPENAI_DEPLOYMENT,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.0
    )

    return response.choices[0].message.content


# ---------- ENDPOINT ----------
@app.post("/search/answer")
def search_answer(req: SearchRequest):
    chunks = hybrid_search(req.query)

    if should_handoff(chunks):
        return {
            "answer": "I couldn't find this information in our help content.",
            "sources": [],
            "handoffFlag": True
        }

    answer = generate_answer(req.query, chunks)

    if answer.strip().lower().startswith("i couldn't find"):
        return {
            "answerText": "I can see some related information, but this would be best answered by an agent. Let me connect you.",
            "sourcesText": "",
            "handoff": True
    }
    return {
    "answerText": answer,
    "sourcesText": format_sources(chunks),
    "handoff": False
}