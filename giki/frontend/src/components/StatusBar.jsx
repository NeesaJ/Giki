import { useState } from 'react';

export default function StatusBar({ status, apiUrl, onScrapeComplete }) {
  const [scraping, setScraping] = useState(false);

  const handleScrape = async () => {
    setScraping(true);
    try {
      const res = await fetch(`${apiUrl}/scrape`, { method: 'POST' });
      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.message || `HTTP ${res.status}`);
      }
      if (data.success) {
        alert(`✅ Scraped ${data.articles_scraped} articles!`);
        onScrapeComplete();
      } else {
        alert(`⚠️ ${data.message || 'Scraping completed with issues'}`);
        if (data.articles_scraped > 0) {
          onScrapeComplete();
        }
      }
    } catch (err) {
      console.error('Scraping error:', err);
      alert('❌ Scraping failed: ' + err.message);
    } finally {
      setScraping(false);
    }
  };

  return (
    <div className="bg-gray-800 p-3 border-b border-gray-700 flex justify-between items-center">
      <div className="text-sm text-gray-400">
        {status ? (
          <span className={status.cache_populated ? 'text-green-400' : 'text-yellow-400'}>
            ● {status.cache_populated ? `${status.article_count} articles loaded` : 'Cache empty'}
          </span>
        ) : (
          <span className="text-red-400">● Connecting...</span>
        )}
      </div>
      {status && !status.cache_populated && (
        <button
          onClick={handleScrape}
          disabled={scraping}
          className="bg-green-600 hover:bg-green-700 px-4 py-2 rounded disabled:opacity-50"
        >
          {scraping ? 'Scraping...' : '📥 Scrape Wiki'}
        </button>
      )}
    </div>
  );
}
