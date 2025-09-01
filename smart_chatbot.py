# smart_chatbot.py
import os, json
from dotenv import load_dotenv
import chromadb
import chromadb.utils.embedding_functions as embedding_functions
from chromadb import PersistentClient
from openai import OpenAI
from summarize_tool import get_summary_by_title
import re, unicodedata


# Cuvinte/forme comune (extinde după nevoie)
_BAD_WORDS = {"plm", "muie", "pula", "pizda"}
_BAD_ROOTS = ("prost", "idiot", "tampit", "bou", "javr", "fut", "drac", "jeg", "nesimtit")

def _normalize_for_filter(s: str) -> str:
    # lower + scoate diacritice
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = s.lower()
    # păstrează doar litere/cifre/spații
    s = re.sub(r"[^\w\s]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s

def is_offensive(text: str) -> bool:
    t = _normalize_for_filter(text)
    tokens = t.split()
    # match exact (plm, muie...)
    if any(tok in _BAD_WORDS for tok in tokens):
        return True
    # match pe rădăcină (ex: prost, prostule, proștilor...)
    if any(any(tok.startswith(root) for root in _BAD_ROOTS) for tok in tokens):
        return True
    return False



# Config & API keys
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
assert OPENAI_API_KEY, "OPENAI_API_KEY lipsă (verifică .env)"

# OpenAI client (după ce avem cheia!)
client = OpenAI(api_key=OPENAI_API_KEY)

# 1. Conectare la Chroma (aceeași cale ca în db_loader.py)
persist_path = os.path.abspath("./chroma_db")
chroma_client = PersistentClient(path=persist_path)

openai_ef = embedding_functions.OpenAIEmbeddingFunction(
    api_key=OPENAI_API_KEY,
    model_name="text-embedding-3-small",
)

# ia colecția existentă
collection = chroma_client.get_collection(
    name="book_summaries",
    embedding_function=openai_ef,
)

# 2. Utilitare
def _normalize_themes(raw) -> str:
    # dacă e listă de caractere -> lipește
    if isinstance(raw, list):
        raw = "".join(raw)
    # resplit pe virgulă, curăță spații, înlocuiește underscore
    parts = [p.strip().replace("_", " ") for p in str(raw).split(",") if p.strip()]
    return ", ".join(parts)

def recommend_books(user_input: str, k: int = 1) -> list[dict]:
    # mapping rapid RO -> EN (ajută query-urile)
    ro_en = {
        "magie": "magic", "prietenie": "friendship",
        "război": "war", "razboi": "war",
        "libertate": "freedom", "control": "control", "distopie": "dystopia",
        " și ": " and ", " si ": " and ",
    }
    q = f" {user_input.lower()} "
    for ro, en in ro_en.items():
        q = q.replace(ro, en)
    q = q.strip()

    results = collection.query(query_texts=[q], n_results=k)

    recs = []
    for doc, meta in zip(results["documents"][0], results["metadatas"][0]):
        themes_str = _normalize_themes(meta.get("themes"))
        recs.append({
            "title": meta.get("title"),
            "themes": themes_str,
            "summary": meta.get("summary"),
            "match_text": doc,
        })
    return recs

# 3. Chat + Tool Calling (gpt-4o-mini ieftin)
def run_chat(user_input: str):
    if is_offensive(user_input):
        return "Te rog să formulezi politicos. Pot să te ajut cu recomandări "
    candidates = recommend_books(user_input, k=3)
    if not candidates:
        return "Nu am găsit nicio carte potrivită."

    tools = [{
        "type": "function",
        "function": {
            "name": "get_summary_by_title",
            "description": "Returnează rezumatul complet pentru un titlu EXACT.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Titlul exact al cărții"}
                },
                "required": ["title"],
            },
        },
    }]

    sys_prompt = (
        "Ești Smart Librarian. Alege cea mai potrivită carte din candidații oferiți, "
        "explică pe scurt de ce, apoi apelează funcția get_summary_by_title cu titlul exact. "
        "Răspunde natural, prietenos, în română."
    )
    rag_context = [{"title": c["title"], "themes": c["themes"]} for c in candidates]

    messages = [
        {"role": "system", "content": sys_prompt},
        {"role": "user", "content": user_input},
        {"role": "system", "content": f"Candidați RAG (titlu + teme): {json.dumps(rag_context, ensure_ascii=False)}"},
    ]

    # modelul spune ce titlu vrea și cere tool-ul
    first = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        tools=tools,
        tool_choice="auto",
        temperature=0.4,
        max_tokens=300,
    )
    msg = first.choices[0].message
    tool_calls = getattr(msg, "tool_calls", None)

    if tool_calls:
        for call in tool_calls:
            if call.function.name == "get_summary_by_title":
                args = json.loads(call.function.arguments or "{}")
                title = args.get("title") or candidates[0]["title"]
                full_summary = get_summary_by_title(title)

                messages.append({"role": "assistant", "tool_calls": [call]})
                messages.append({
                    "role": "tool",
                    "tool_call_id": call.id,
                    "name": "get_summary_by_title",
                    "content": full_summary,
                })

        # -- modelul redactează răspunsul final, conversațional
        final = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=0.4,
            max_tokens=450,
        )
        return final.choices[0].message.content

    # fallback– dacă nu a folosit tool-ul
    best = candidates[0]
    return (
        f"Îți recomand **{best['title']}** — teme: {best['themes']}.\n"
        f"{get_summary_by_title(best['title'])}"
    )

# 4. CLI loop
if __name__ == "__main__":
    print("Smart Librarian Chat – scrie ce carte vrei!")
    while True:
        q = input("\n👤 Tu: ")
        if q.lower() in ["exit", "quit"]:
            break

        # Filtru de limbaj nepotrivit: nu trimite mai departe la RAG/LLM
        if is_offensive(q):
            print("Te rog să folosești un limbaj respectuos. Sunt aici să te ajut cu recomandări de cărți ")
            continue

        print("", run_chat(q))
