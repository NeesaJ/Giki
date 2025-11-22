import re
from database import get_all_articles
from typing import List, Dict

# === TEXT CHUNKING ===
def chunk_text(text, max_length=1000):
    """Split long text into smaller chunks, keeping paragraphs intact if possible."""
    paragraphs = re.split(r"\n\n+", text)
    chunks = []
    for para in paragraphs:
        if len(para) <= max_length:
            chunks.append(para)
        else:
            # Split by sentence if needed
            sentences = re.split(r'(?<=[.!?])\s+', para)
            curr = ""
            for sentence in sentences:
                if len(curr) + len(sentence) < max_length:
                    curr += (" " if curr else "") + sentence
                else:
                    if curr:
                        chunks.append(curr.strip())
                    curr = sentence
            if curr:
                chunks.append(curr.strip())
    return [c.strip() for c in chunks if c.strip()]

# === KEYWORD RETRIEVAL ===
def retrieve_relevant_chunks(query, top_k=5):
    """
    Find most relevant wiki chunks for user query by simple keyword matching.
    Returns list of dicts [{text, title, url, score}]
    """
    query_words = set(re.findall(r"\w+", query.lower()))
    raw_articles = get_all_articles()
    results = []
    for art in raw_articles:
        title = art["title"]
        url = art["url"]
        article_chunks = chunk_text(art["content"])
        for chunk in article_chunks:
            chunk_words = set(re.findall(r"\w+", chunk.lower()))
            score = len(query_words & chunk_words) / (len(query_words) or 1)
            if score > 0:  # Only keep chunks with at least one matching word
                results.append({
                    "text": chunk,
                    "title": title,
                    "url": url,
                    "score": score
                })
    # Sort by score (descending), then by chunk length (descending for denser info)
    results.sort(key=lambda x: (x["score"], len(x["text"])), reverse=True)
    return results[:top_k]

# === FORMAT FOR GEMINI ===
def prepare_gemini_context(chunks: List[Dict]) -> str:
    """
    Format chunks into AI prompt context, including titles and URLs.
    """
    out = ["Context from Minecraft Wiki:\n"]
    for c in chunks:
        out.append(f'From "{c["title"]}" ({c["url"]}):\n{c["text"]}\n')
    return "\n".join(out)
