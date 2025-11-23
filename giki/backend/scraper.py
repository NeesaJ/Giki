import requests
import time
from bs4 import BeautifulSoup
from typing import List, Dict
import traceback

# USE FANDOM WIKI - it's more permissive than minecraft.wiki
BASE_URL = "https://minecraft.fandom.com"
CATEGORIES_TO_SCRAPE = [
    "/wiki/Mob",
    "/wiki/Item",
    "/wiki/Block",
    "/wiki/Crafting",
    "/wiki/Diamond",
    "/wiki/Pickaxe",
    "/wiki/Creeper",
    "/wiki/Redstone",
    "/wiki/Enchanting",
    "/wiki/Brewing",
]

RATE_LIMIT_SECONDS = 3.0  # Be more polite

# Use a session to maintain cookies
session = requests.Session()

def get_headers():
    """Return realistic browser headers"""
    return {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'none',
        'Cache-Control': 'max-age=0'
    }

def test_wiki_connection():
    """Test if we can reach the wiki"""
    print("\n" + "="*60)
    print("TESTING WIKI CONNECTION")
    print("="*60)
    try:
        test_url = BASE_URL
        print(f"Attempting to connect to: {test_url}")
        r = session.get(test_url, headers=get_headers(), timeout=10)
        print(f"✓ Connection successful! Status code: {r.status_code}")
        print(f"✓ Response size: {len(r.text)} bytes")
        return True
    except Exception as e:
        print(f"✗ CONNECTION FAILED: {e}")
        traceback.print_exc()
        return False

def clean_html(html: str) -> str:
    """Remove HTML tags and navigation, return only article text."""
    try:
        print("    [clean_html] Cleaning HTML...")
        soup = BeautifulSoup(html, "html.parser")
        
        # Remove unwanted elements (Fandom has different class names)
        removed = 0
        for selector in ["nav", ".navigation", ".sidebar", ".footer", "#catlinks", ".noprint", "script", "style"]:
            for tag in soup.select(selector):
                tag.extract()
                removed += 1
        print(f"    [clean_html] Removed {removed} elements")
        
        text = soup.get_text(separator="\n")
        cleaned = '\n'.join([line.strip() for line in text.splitlines() if line.strip()])
        print(f"    [clean_html] Cleaned text: {len(cleaned)} chars")
        
        return cleaned
    except Exception as e:
        print(f"    [clean_html] ERROR: {e}")
        return ""

def scrape_article(url: str) -> Dict:
    """Fetch and clean a single wiki article."""
    print(f"\n{'='*60}")
    print(f"SCRAPING: {url}")
    print(f"{'='*60}")
    
    try:
        full_url = url if url.startswith("http") else BASE_URL + url
        print(f"[1/6] URL: {full_url}")
        
        print(f"[2/6] Sending request...")
        r = session.get(full_url, headers=get_headers(), timeout=15)
        print(f"[2/6] Status: {r.status_code}, Size: {len(r.text)} bytes")
        
        if r.status_code != 200:
            print(f"[2/6] ✗ Bad status: {r.status_code}")
            if r.status_code == 403:
                print("      FORBIDDEN - Wiki is blocking us!")
            return None
        
        print(f"[3/6] Parsing HTML...")
        soup = BeautifulSoup(r.text, "html.parser")
        print(f"[3/6] ✓ Parsed")
        
        print(f"[4/6] Extracting title...")
        # Try multiple title sources
        title_elem = soup.find("h1", class_="page-header__title") or soup.find("h1") or soup.find("title")
        if title_elem:
            title = title_elem.text.strip()
            print(f"[4/6] ✓ Title: '{title[:50]}'")
        else:
            title = url.split("/")[-1].replace("_", " ").title()
            print(f"[4/6] ⚠ Fallback title: '{title}'")
        
        print(f"[5/6] Cleaning content...")
        cleaned = clean_html(r.text)
        if not cleaned or len(cleaned) < 50:
            print(f"[5/6] ✗ Content too short: {len(cleaned)} chars")
            return None
        print(f"[5/6] ✓ Content: {len(cleaned)} chars")
        
        print(f"[6/6] Building article...")
        article = {
            "title": title[:500],
            "content": cleaned[:50000],
            "url": full_url,
            "category": url.split("/")[-1][:100]
        }
        print(f"[6/6] ✓ SUCCESS!")
        
        return article
        
    except requests.exceptions.HTTPError as e:
        print(f"✗ HTTP ERROR: {e}")
        return None
    except requests.exceptions.Timeout:
        print(f"✗ TIMEOUT after 15 seconds")
        return None
    except Exception as e:
        print(f"✗ ERROR: {e}")
        traceback.print_exc()
        return None

def scrape_minecraft_wiki_full() -> List[Dict]:
    """Scrape multiple wiki pages."""
    print("\n" + "="*60)
    print("=== STARTING SCRAPE ===")
    print("="*60)
    
    if not test_wiki_connection():
        print("✗ Cannot connect. Aborting.")
        return []
    
    articles = []
    total = len(CATEGORIES_TO_SCRAPE)
    
    print(f"\nScraping {total} URLs from {BASE_URL}")
    print(f"Rate limit: {RATE_LIMIT_SECONDS} seconds\n")
    
    for idx, page_url in enumerate(CATEGORIES_TO_SCRAPE, 1):
        print(f"\n{'#'*60}")
        print(f"PROGRESS: {idx}/{total} ({int(idx/total*100)}%)")
        print(f"{'#'*60}")
        
        article = scrape_article(page_url)
        
        if article:
            articles.append(article)
            print(f"✓ SUCCESS! Total: {len(articles)}")
        else:
            print(f"✗ FAILED: {page_url}")
        
        if idx < total:
            print(f"\n💤 Waiting {RATE_LIMIT_SECONDS} seconds...")
            time.sleep(RATE_LIMIT_SECONDS)
    
    print("\n" + "="*60)
    print("=== COMPLETE ===")
    print(f"Succeeded: {len(articles)}/{total}")
    print("="*60 + "\n")
    
    return articles