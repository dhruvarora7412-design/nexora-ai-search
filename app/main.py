import os
import httpx
from fastapi import FastAPI, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

APP_NAME = os.getenv("APP_NAME", "Nexora")
SEARXNG_URL = os.getenv("SEARXNG_URL", "http://searxng:8080").rstrip("/")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://ollama:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")

app = FastAPI(title=f"{APP_NAME} API", version="0.1.0")
app.mount("/static", StaticFiles(directory="app/static"), name="static")

class AnswerRequest(BaseModel):
    query: str = Field(min_length=1, max_length=1000)
    results: list[dict] = Field(default_factory=list)

@app.get("/")
async def index():
    return FileResponse("app/static/index.html")

@app.get("/api/health")
async def health():
    return {"status": "ok", "service": APP_NAME}

@app.get("/api/search")
async def search(q: str = Query(..., min_length=1, max_length=500),
                 category: str = "general"):
    allowed = {"general", "images", "news", "videos"}
    if category not in allowed:
        category = "general"
    params = {"q": q, "format": "json", "categories": category, "language": "auto"}
    try:
        async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
            response = await client.get(f"{SEARXNG_URL}/search", params=params)
            response.raise_for_status()
            data = response.json()
        items = []
        for item in data.get("results", [])[:15]:
            items.append({
                "title": item.get("title") or "Untitled result",
                "url": item.get("url") or "",
                "content": item.get("content") or "",
                "engine": item.get("engine") or "",
                "publishedDate": item.get("publishedDate"),
                "thumbnail": item.get("thumbnail") or ""
            })
        return {"query": q, "category": category, "results": items,
                "count": len(items), "total": data.get("number_of_results", len(items))}
    except Exception:
        return {"query": q, "category": category, "results": [],
                "count": 0, "error": "Search service is unavailable. Check that SearXNG is running."}

@app.post("/api/answer")
async def answer(body: AnswerRequest):
    if not body.results:
        return {"answer": "I couldn't find results to summarize. Try a different search.", "available": False}
    source_block = "\n\n".join(
        f"[{i+1}] {r.get('title','')}\nURL: {r.get('url','')}\nSnippet: {r.get('content','')}"
        for i, r in enumerate(body.results[:8])
    )
    prompt = (
        "You are Nexora, an evidence-grounded web research assistant. Answer the user's question "
        "using only the supplied search-result titles and snippets. Do not invent facts, statistics, "
        "quotes, or URLs. If evidence is incomplete or conflicting, clearly say so. Cite claims using "
        "the provided source numbers like [1] or [2]. Keep the answer structured and concise.\n\n"
        f"Question: {body.query}\n\nSources:\n{source_block}\n\nAnswer:"
    )
    try:
        async with httpx.AsyncClient(timeout=100) as client:
            response = await client.post(
                f"{OLLAMA_URL}/api/generate",
                json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False}
            )
            response.raise_for_status()
            payload = response.json()
        return {"answer": payload.get("response", "").strip(),
                "available": True, "model": OLLAMA_MODEL}
    except Exception:
        return {
            "answer": "Your web results are available, but the local AI model is not running yet. "
                      "Start Ollama and download the configured model to enable AI answers.",
            "available": False,
            "setup_hint": f"ollama pull {OLLAMA_MODEL}"
        }
