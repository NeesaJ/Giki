# Giki: Minecraft Wiki AI Chatbot

Giki is an AI-powered chatbot that answers all your Minecraft questions using the official Minecraft wiki. Built for hackathons and Minecraft fans alike, Giki demonstrates a robust one-time scraping, retrieval-augmented generation (RAG), and advanced LLM integration with a sleek, gamer-themed UI.

---

## ✨ Features
- **Minecraft-Focused**: All answers are sourced from the official [minecraft.wiki](https://minecraft.wiki)
- **One-Time Scraping**: Wiki is scraped and cached once; all questions are answered from your local, up-to-date database
- **Retrieval-Augmented Generation (RAG)**: Finds the most relevant wiki article chunks in real time
- **Gemini LLM Integration**: Uses Google Gemini API for smart, context-rich answers
- **Sources with Every Answer**: See exactly where your answers came from
- **Clean, Minecraft-inspired UI**: Dark/pixellated style with Tailwind CSS

---

## 🛠️ Tech Stack
- **Frontend**: React (Vite), Tailwind CSS
- **Backend**: FastAPI (Python), SQLite, BeautifulSoup4, Google Gemini API
- **Environment**: .env (for API keys)

---

## 🚀 Prerequisites
- Python 3.8+
- Node.js (16+ recommended)

---

## 1. ⚙️ Backend Setup

```bash
cd backend
pip install -r requirements.txt
# Copy the .env.example to .env and add your Gemini API key
cp ../.env .env
```

- Edit `.env` and set:
  ```
  GEMINI_API_KEY=your-gemini-api-key-here
  ```
- **Get your API key:**
    - Sign up for Google AI Studio: https://aistudio.google.com/
    - Create a Gemini API key: https://makersuite.google.com/app/apikey
    - Paste your key into `.env`

- Start backend server:
```bash
uvicorn main:app --reload
```
(Default is http://localhost:8000)

---

## 2. 🎮 Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

- Open the displayed localhost URL in your browser
- The React app will connect to your backend API at http://localhost:8000

---

## 3. 🏁 First-Time Use
- On first launch, click "Scrape Wiki" in the UI to populate the database (takes a few minutes)
- Once loaded, ask Minecraft questions like "How do I craft a diamond pickaxe?"
- Answers will include clickable wiki sources

---

## 📄 .env and Safety
- **Never commit real API keys!**
- `.env` is included in `.gitignore` by default.
- Your Gemini key and SQLite database will NOT be committed accidentally.

---

## 🌱 Initialize and Push to Git

```bash
git init
git add .
git commit -m "Initial commit: Giki Minecraft wiki chatbot"
git branch -M main
git remote add origin <your-repo-url>
git push -u origin main
```

Replace `<your-repo-url>` with your repository address.

---

## 💡 Architecture and Approach
- **Scraping Strategy**: Scrapes the wiki on demand, then runs 100% from local SQLite cache. All answers use only the cached data.
- **RAG Pipeline**: User questions are matched against relevant wiki chunks before being sent to Gemini, making answers both accurate and grounded.
- **No third-party data access after scrape**: All responses are local, fast, and reliable. Re-scrape only after major Minecraft updates!

---

## 🏆 Perfect for: 
- Gaming hackathons
- AI demos
- Minecraft fans wanting instant, sourced answers
