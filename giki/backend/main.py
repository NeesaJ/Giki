from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv

from database import init_db, is_cache_populated, get_article_count, save_articles, clear_cache
from scraper import scrape_minecraft_wiki_full
from rag import retrieve_relevant_chunks, prepare_gemini_context

import google.generativeai as genai

load_dotenv()

GENAI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GENAI_API_KEY:
    print("\u26a0\ufe0f  No Gemini API key in .env! Gemini calls will fail.")
genai.configure(api_key=GENAI_API_KEY)

app = FastAPI()

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup():
    """Initialize database on startup."""
    init_db()
    if not is_cache_populated():
        print("\u26a0\ufe0f  Database is empty! Call POST /scrape to populate wiki data.")
    else:
        count = get_article_count()
        print(f"\u2705 Database loaded with {count} articles.")

@app.get("/ping")
def ping():
    """Test endpoint for server health."""
    return {"status": "ok"}

@app.get("/status")
def status():
    """Check if SQLite wiki cache is populated."""
    populated = is_cache_populated()
    count = get_article_count() if populated else 0
    return {
        "cache_populated": populated,
        "article_count": count,
        "message": "Ready to answer questions" if populated else "Database empty - run /scrape first"
    }

@app.post("/scrape")
def trigger_scrape():
    """Manually trigger wiki scraping (one-time use)."""
    if is_cache_populated():
        return {"message": "Database already populated. Use /clear if you want to re-scrape."}
    print("\ud83d\udd04 Starting Minecraft wiki scrape...")
    articles = scrape_minecraft_wiki_full()
    save_articles(articles)
    print(f"\u2705 Scraping complete! Saved {len(articles)} articles.")
    return {
        "success": True,
        "articles_scraped": len(articles),
        "message": "Wiki data cached successfully"
    }

@app.post("/clear")
def clear_database():
    """Clear out cached articles for fresh re-scrape."""
    clear_cache()
    return {"message": "Database cleared"}

@app.post("/ask")
def ask_question(request: Request):
    """
    Answer Minecraft questions using cached wiki data + Gemini.
    Request: {"question": "how do I craft a diamond pickaxe?"}
    """
    payload = None
    try:
        payload = request.json() if hasattr(request, 'json') else None
    except Exception:
        pass
    
    import json
    if not payload:
        try:
            payload = json.loads(request.body().decode("utf-8"))
        except Exception:
            raise HTTPException(status_code=400, detail="Malformed JSON request.")
    question = (payload or {}).get("question")
    if not question:
        raise HTTPException(status_code=400, detail="Missing 'question' field.")
    if not is_cache_populated():
        raise HTTPException(status_code=400, detail="Database empty - run /scrape first.")
    # 1. Retrieval
    chunks = retrieve_relevant_chunks(question, top_k=5)
    if not chunks:
        raise HTTPException(status_code=404, detail="No relevant wiki content found.")
    # 2. Format for Gemini
    context = prepare_gemini_context(chunks)
    # 3. Call Gemini
    prompt = f"""You are a Minecraft expert assistant. Answer the user's question using ONLY the information from the Minecraft wiki provided below. Be concise and accurate.\n\nWiki Context:\n{context}\n\nUser Question: {question}\n\nAnswer:"""
    try:
        model = genai.GenerativeModel("gemini-2.0-flash-exp")
        response = model.generate_content(prompt)
        answer = response.text
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gemini API error: {e}")
    # 4. Return answer and sources
    sources = [chunk["url"] for chunk in chunks]
    return {
        "answer": answer,
        "sources": list(set(sources))
    }
