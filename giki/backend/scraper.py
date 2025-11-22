import requests
import time
from bs4 import BeautifulSoup
from typing import List, Dict

BASE_URL = "https://minecraft.wiki"
CATEGORIES_TO_SCRAPE = [
    # This is just a sample. For full scraping, add all required category URLs later.
    "/wiki/Mob",
    "/wiki/Item",
]

RATE_LIMIT_SECONDS = 1.0

def clean_html(html: str) -> str:
    """Remove HTML tags and navigation, return only article readable text."""
    soup = BeautifulSoup(html, "html.parser")
    # Remove navbars, sidebars, and elements not relevant to content
    for selector in [".mw-navigation", ".sidebar", "#catlinks", "nav"]:
        for tag in soup.select(selector):
            tag.extract()
    text = soup.get_text(separator="\n")
    # Extra cleaning: remove excessive newlines
    return '\n'.join([line.strip() for line in text.splitlines() if line.strip()])

def scrape_article(url: str) -> Dict:
    """Fetch and clean a single Minecraft wiki article."""
    try:
        full_url = url if url.startswith("http") else BASE_URL + url
        r = requests.get(full_url)
        r.raise_for_status()
        cleaned = clean_html(r.text)
        title = BeautifulSoup(r.text, "html.parser").find("h1").text.strip()
        # Guess category from URL pattern, or meta for now
        category = url.split("/")[-1]
        return {
            "title": title,
            "content": cleaned,
            "url": full_url,
            "category": category
        }
    except Exception as e:
        print(f"Error scraping {url}: {e}")
        return None

def scrape_minecraft_wiki_full() -> List[Dict]:
    """One-time comprehensive scrape. Returns list of article dicts."""
    articles = []
    total = len(CATEGORIES_TO_SCRAPE)
    for idx, page_url in enumerate(CATEGORIES_TO_SCRAPE, 1):
        print(f"Scraping {idx}/{total} - {page_url}")
        article = scrape_article(page_url)
        if article:
            articles.append(article)
        time.sleep(RATE_LIMIT_SECONDS)
    print(f"Finished scraping. Total articles: {len(articles)}")
    return articles
