// App.jsx
// Root component for Giki frontend
import { useState, useEffect } from 'react';
import ChatInterface from './components/ChatInterface';
import StatusBar from './components/StatusBar';

export default function App() {
  const [status, setStatus] = useState(null);
  const API_URL = 'http://localhost:8000';

  useEffect(() => {
    // Check backend status on load
    fetch(`${API_URL}/status`)
      .then(res => res.json())
      .then(data => setStatus(data))
      .catch(err => console.error('Failed to fetch status:', err));
  }, []);

  return (
    <div className="min-h-screen bg-gray-900 text-white">
      <header className="bg-green-800 p-4 shadow-lg">
        <h1 className="text-3xl font-bold text-center">🎮 Giki - Minecraft Wiki AI</h1>
      </header>
      <StatusBar status={status} apiUrl={API_URL} onScrapeComplete={() => window.location.reload()} />
      <main className="container mx-auto p-4 max-w-4xl">
        {status?.cache_populated ? (
          <ChatInterface apiUrl={API_URL} />
        ) : (
          <div className="text-center mt-20">
            <p className="text-xl text-gray-400">Database is empty. Click \"Scrape Wiki\" above to get started.</p>
          </div>
        )}
      </main>
    </div>
  );
}
