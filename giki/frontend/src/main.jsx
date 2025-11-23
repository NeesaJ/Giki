// main.jsx
// Entry point for React app
import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';
import './index.css'; // for Tailwind

console.log('🚀 main.jsx loaded, mounting React...');

const rootElement = document.getElementById('root');
if (!rootElement) {
  console.error('❌ Root element not found!');
  alert('Root element not found! Check HTML.');
} else {
  console.log('✅ Root element found, creating React root...');
  try {
    const root = ReactDOM.createRoot(rootElement);
    root.render(
      <React.StrictMode>
        <App />
      </React.StrictMode>
    );
    console.log('✅ React app mounted successfully!');
  } catch (error) {
    console.error('❌ Error mounting React:', error);
    alert('React mounting error: ' + error.message);
  }
}
