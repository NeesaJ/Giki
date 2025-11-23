// App.jsx
// Root component for Giki frontend
import { useState, useEffect } from 'react';
import ChatInterface from './components/ChatInterface';
import StatusBar from './components/StatusBar';

export default function App() {
  const [status, setStatus] = useState(null);
  const [error, setError] = useState(null);
  const API_URL = 'http://127.0.0.1:8000';

  useEffect(() => {
    // Check backend status on load
    console.log('Fetching backend status...');
    fetch(`${API_URL}/status`)
      .then(res => {
        console.log('Status response:', res.status);
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        return res.json();
      })
      .then(data => {
        console.log('Status data:', data);
        setStatus(data);
      })
      .catch(err => {
        console.error('Failed to fetch status:', err);
        setError(err.message);
      });
  }, []);

  // Simple test to verify React is rendering
  console.log('App component rendering, status:', status, 'error:', error);

  return (
    <div className="min-h-screen bg-gray-900 text-white" style={{ backgroundColor: '#111827', color: 'white', padding: '20px' }}>
      <header className="bg-green-800 p-4 shadow-lg">
        <h1 className="text-3xl font-bold text-center">🎮 Giki - Minecraft Wiki AI</h1>
      </header>
      {error && (
        <div className="bg-red-600 p-4 text-center">
          <p>⚠️ Backend connection error: {error}</p>
          <p className="text-sm mt-2">Make sure your backend is running on {API_URL}</p>
        </div>
      )}
      <StatusBar status={status} apiUrl={API_URL} onScrapeComplete={() => window.location.reload()} />
      <main className="container mx-auto p-4 max-w-4xl">
        {status?.cache_populated ? (
          <ChatInterface apiUrl={API_URL} />
        ) : status === null ? (
          <div className="text-center mt-20">
            <p className="text-xl text-gray-400">Loading...</p>
          </div>
        ) : (
          <div className="text-center mt-20">
            <p className="text-xl text-gray-400">Database is empty. Click "Scrape Wiki" above to get started.</p>
          </div>
        )}
      </main>
    </div>
  );
}
