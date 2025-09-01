# Smart Librarian – RAG + Tool Calling

Chatbot AI care recomandă cărți după interesele utilizatorului folosind:

- OpenAI Embeddings (text-embedding-3-small)
- ChromaDB (vector store local, persistent)
- RAG (căutare semantică după teme/context)
- Tool calling: get_summary_by_title(title) pentru rezumat detaliat după recomandare
- Filtru limbaj nepotrivit (regex, normalize diacritice) → blochează prompturile ofensatoare
- TTS (Text-to-Speech, gpt-4o-mini-tts) → opțional generează audio .mp3 cu recomandarea 
- Image Generation (gpt-image-1) → opțional generează copertă/ilustrație sugestivă 
- Backend REST API (FastAPI) → expune endpoint /api/recommendations 
- Frontend UI (React + Vite + TypeScript) → interfață grafică în browser, audio + imagine

 ##Cerințe acoperite:
1. Bază de date cu 10 cărți: book_summaries_normalized_from_user.json → încărcată în Chroma
2. Vector store non-OpenAI: Chroma (PersistentClient), embeddings OpenAI3. 
3. Chatbot (CLI) cu RAG → recomandare carte
4. Tool get_summary_by_title(title) → înregistrat ca tool în OpenAI Chat API; LLM îl apelează automat
5. (Opțional) Filtru limbaj nepotrivit: blochează promptul ofensator înainte de RAG/LLM

## Structura proiectului    
smart_librarian/
├─ book_summaries.json                          
├─ book_summaries_normalized_from_user.json     # 10+ cărți (titlu, summary, themes)
├─ db_loader.py                                 # încarcă JSON → Chroma
├─ smart_chatbot.py                             # CLI + RAG + tool calling + TTS + Image
├─ summarize_tool.py                            # funcția locală get_summary_by_title(title)
├─ main_cli.py                                  # varianta CLI clasică inițială
├─ backend/
│   ├─ main.py                                  # FastAPI API server (/api/recommendations)
│   ├─ requirements.txt                         # dep backend (fastapi, uvicorn, etc.)
│   └─ .env                                     # OPENAI_API_KEY + setări TTS/IMG
├─ frontend/                                    # React + Vite + TS UI
│   ├─ src/App.tsx                              # UI simplă cu input + rezultate + audio/img
│   ├─ src/main.tsx
│   └─ .env                                     # VITE_API_BASE=http://localhost:8081
├─ chroma_db/                                   # se creează automat (persistență Chroma)
├─ requirements.txt                             # dep principale (OpenAI, chromadb, etc.)
└─ .env                                         # OPENAI_API_KEY

 ## Cerinte:
- Python 3.10+
- Cheie OpenAI valabila (OPENAI_API_KEY)
- Node.js
- venv+npm

## Instalare:
- activare mediul venv: python -m venv venv
                        .\venv\Scripts\activate
- istalare dependente: pip install -r requirements.txt
- setare cheie openAI in .env(creare fiser care continure OPENAI_API_KEY)
         
        **Backend:**
- cd backend
- pip install -r requirements.txt
- uvicorn main:app --reload --port 8081
##Testare API:
Health check: http://localhost:8081/health
Docs (Swagger): http://localhost:8081/docs
**Exemplu request:**
{
  "query": "distopii despre libertate și control",
  "tts": true,
  "image": true
}
**Exemplu raspuns:**
{
  "answer": "Cred că cea mai potrivită carte dintre candidați este „1984” de George Orwell. Aceasta abordează teme profunde legate de controlul totalitar, libertate și rezistență, oferind o privire întunecată asupra unei societăți în care fiecare aspect al vieții este supravegheat și controlat. Povestea lui Winston Smith și lupta sa pentru a păstra umanitatea și adevărul într-un sistem opresiv este extrem de relevantă și provocatoare, invitând cititorii să reflecteze asupra libertății și a prețului pe care îl plătim pentru ea.\n\nIată un rezumat al cărții:\n\nÎn Oceania, Partidul controlează fiecare aspect al vieții prin supraveghere, cenzură și rescrierea trecutului. Winston Smith încearcă să-și păstreze umanitatea și adevărul într-un sistem care pedepsește gândirea liberă. Relația lui cu Julia devine un act de rebeliune, dar mecanismele de represiune ale Partidului sunt necruțătoare. Romanul examinează manipularea, frica și fragilitatea libertății.",
  "audio_url": "/static/audio/recomandare_20250901_171311.mp3",
  "image_url": "/static/images/recomandare_20250901_171322.png"
}

        **Frontend:**
- cd frontend
- npm install
- npm run dev - pentru pornire
UI disponibil la: http://localhost:5173
- creeaza frontend/.env: VITE_API_BASE=http://localhost:8081



    Încărcare date în Chroma:
python db_loader.py

    Rulare chatbot(CLI):
python smart_chatbot.py

    Exemple de întrebări:
Vreau o carte despre prietenie și magie
Ce recomanzi pentru cineva care iubește povești de război?
freedom
friendship and magic
magie