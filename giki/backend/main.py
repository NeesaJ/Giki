from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
import os
import google.generativeai as genai

from database import init_db, is_cache_populated, get_article_count, save_articles, clear_cache
from scraper import scrape_minecraft_wiki_full
from rag import retrieve_relevant_chunks, prepare_gemini_context

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

app = FastAPI()

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# Pydantic model for request validation
class QuestionRequest(BaseModel):
    question: str

@app.on_event("startup")
def startup():
    init_db()

@app.get("/ping")
def ping():
    return {"status": "ok"}

@app.get("/status")
def status():
    populated = is_cache_populated()
    count = get_article_count() if populated else 0
    return {"cache_populated": populated, "article_count": count}

@app.post("/scrape")
def trigger_scrape():
    try:
        if is_cache_populated():
            return {"message": "Database already populated"}
        articles = scrape_minecraft_wiki_full()
        if not articles:
            return {"success": False, "articles_scraped": 0}
        save_articles(articles)
        return {"success": True, "articles_scraped": len(articles), "articles_in_db": get_article_count()}
    except Exception as e:
        return {"success": False, "message": str(e)}

@app.post("/clear")
def clear_database():
    clear_cache()
    return {"message": "Database cleared"}

@app.get("/list-models")
def list_available_models():
    try:
        models = genai.list_models()
        available = []
        for m in models:
            available.append({
                "name": m.name,
                "display_name": m.display_name,
                "supported_methods": m.supported_generation_methods
            })
        return {"models": available}
    except Exception as e:
        return {"error": str(e)}

@app.post("/ask")
def ask_question(data: QuestionRequest):
    print("=" * 50)
    print("RECEIVED REQUEST")
    print(f"Data object: {data}")
    print(f"Question attribute: {data.question}")
    print(f"Question value: '{data.question}'")
    print(f"Question type: {type(data.question)}")
    print("=" * 50)
    
    question = data.question
    
    if not question or not question.strip():
        print("ERROR: Question is empty or None")
        raise HTTPException(status_code=400, detail="Missing question")
    
    print(f"✓ Question validated: {question}")
    
    if not is_cache_populated():
        print("ERROR: Database is empty")
        raise HTTPException(status_code=400, detail="Database empty")
    
    print("✓ Database is populated")
    
    chunks = retrieve_relevant_chunks(question, top_k=5)
    print(f"✓ Retrieved {len(chunks) if chunks else 0} chunks")
    
    if not chunks:
        print("ERROR: No chunks found")
        raise HTTPException(status_code=404, detail="No content found")
    
    context = prepare_gemini_context(chunks)
    print(f"✓ Context prepared (length: {len(context)})")
    
    prompt = f"You are a Minecraft expert. Answer using this context:\n\n{context}\n\nQuestion: {question}\n\nAnswer:"
    print(f"✓ Prompt created")
    
    try:
        print("Calling Gemini API...")
        model = genai.GenerativeModel("models/gemini-2.5-flash")
        response = model.generate_content(prompt)
        answer = response.text
        print(f"✓ Gemini response received (length: {len(answer)})")
    except Exception as e:
        print(f"ERROR in Gemini API: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    
    sources = [chunk["url"] for chunk in chunks]
    print(f"✓ Returning answer with {len(sources)} sources")
    print("=" * 50)
    
    return {"answer": answer, "sources": list(set(sources))}