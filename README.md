Smart Librarian – RAG + Tool Calling

Chatbot AI care recomandă cărți după interesele utilizatorului folosind:
- OpenAI Embeddings (text-embedding-3-small)
- ChromaDB (vector store local, persistent)
- RAG (căutare semantică după teme/context)
- Tool calling: get_summary_by_title(title) pentru rezumat detaliat după recomandare

    Cerințe acoperite:
1. Bază de date cu 10 cărți: book_summaries_normalized_from_user.json → încărcată în Chroma
2. Vector store non-OpenAI: Chroma (PersistentClient), embeddings OpenAI3. 
3. Chatbot (CLI) cu RAG → recomandare carte
4. Tool get_summary_by_title(title) → înregistrat ca tool în OpenAI Chat API; LLM îl apelează automat
5. (Opțional) Filtru limbaj nepotrivit: blochează promptul ofensator înainte de RAG/LLM
    
    Sructura Proiectului:
smart_librarian/
├─ book_summaries.json                          # sursă inițială 
├─ book_summaries_normalized_from_user.json     # 10+ cărți (titlu, summary, themes)
├─ db_loader.py                                 # încarcă JSON → Chroma (persistent)
├─ smart_chatbot.py                             # CLI + RAG + tool calling + TTS
├─ summarize_tool.py                            # CLI + RAG + tool calling + TTS, tool local: get_summary_by_title(title)
├─ chroma_db/                                   # se creează automat (persistență Chroma)
├─ requirements.txt
└─ .env                                         #OPENAI_API_KEY

    Cerinte:
- Python 3.10+
- Cheie OpenAI valabila (OPENAI_API_KEY)

    Instalare:
- activare mediul venv: python -m venv venv
                        .\venv\Scripts\activate
- istalare dependente: pip install -r requirements.txt
- setare cheie openAI in .env(creare fiser care continure OPENAI_API_KEY)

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