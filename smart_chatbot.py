# smart_chatbot.py
import os, json
from dotenv import load_dotenv
import chromadb
import chromadb.utils.embedding_functions as embedding_functions
from chromadb import PersistentClient
from openai import OpenAI
from summarize_tool import get_summary_by_title
import re, unicodedata
from pathlib import Path
import base64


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
# 1. Conectare la Chroma (cale relativă la acest fișier)
BASE_DIR = Path(__file__).resolve().parent
persist_path = str((BASE_DIR / "chroma_db").resolve())
chroma_client = PersistentClient(path=persist_path)



openai_ef = embedding_functions.OpenAIEmbeddingFunction(
    api_key=OPENAI_API_KEY,
    model_name="text-embedding-3-small",
)

# ia colecția existentă
collection = chroma_client.get_or_create_collection(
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


def text_to_speech_openai(
    text: str,
    out_path: str = "tts/recomandare.mp3",
    voice: str = "alloy",
    model: str = "gpt-4o-mini-tts",
) -> str:
    """Generează audio din text și salvează la `out_path`."""
    if not text or not text.strip():
        raise ValueError("Text gol pentru TTS.")
    p = Path(out_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    # scrie stream-ul direct în fișier
    with client.audio.speech.with_streaming_response.create(
        model=model,
        voice=voice,
        input=text,
    ) as response:
        response.stream_to_file(str(p))
    return str(p)


def try_play(filepath: str) -> bool:
    """Deschide fișierul audio cu playerul implicit al OS-ului (fără dependențe)."""
    try:
        import sys, os, subprocess
        if sys.platform.startswith("darwin"):
            subprocess.Popen(["open", filepath])          # macOS
        elif sys.platform.startswith("win"):
            os.startfile(filepath)                        # Windows
        else:
            subprocess.Popen(["xdg-open", filepath])      # Linux
        return True
    except Exception:
        return False

def try_open_file(filepath: str) -> bool:
    """Deschide orice fișier (imagine etc.) cu aplicația implicită a OS-ului."""
    try:
        import sys, os, subprocess
        if sys.platform.startswith("darwin"):
            subprocess.Popen(["open", filepath])          # macOS
        elif sys.platform.startswith("win"):
            os.startfile(filepath)                        # Windows
        else:
            subprocess.Popen(["xdg-open", filepath])      # Linux
        return True
    except Exception:
        return False


def generate_image_for_recommendation(
    answer_text: str,
    out_path: str | None = None,
    size: str = None,
    model: str = None,
) -> str:
    """
    Generează o imagine reprezentativă (stil copertă/temă) pe baza răspunsului complet
    al chatbotului (recomandare + rezumat). Returnează calea fișierului PNG.
    """
    if not answer_text or not answer_text.strip():
        raise ValueError("Nu am text pentru a genera imaginea.")

    # setări din .env, cu fallback la valori bune
    size = size or os.getenv("IMG_SIZE", "1024x1024")          # 256x256, 512x512, 1024x1024
    model = model or os.getenv("IMG_MODEL", "gpt-image-1")

    # prompt: cerem imagine ORIGINALĂ, fără text/logo, inspirată de rezumat
    prompt = (
        "Create an original, text-free, book-cover style illustration inspired by the "
        "following Romanian book recommendation and summary. Do NOT include any text, "
        "titles, or logos. Focus on the mood and themes; keep it tasteful and cinematic.\n\n"
        f"{answer_text}\n\n"
        "Final image: no text elements."
    )

    # cale de salvare
    from datetime import datetime
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = out_path or f"images/recomandare_{ts}.png"

    # asigură folderul
    p = Path(out_path)
    p.parent.mkdir(parents=True, exist_ok=True)

    # apel la API-ul de imagini
    resp = client.images.generate(
        model=model,
        prompt=prompt,
        size=size,
    )
    img_b64 = resp.data[0].b64_json
    img_bytes = base64.b64decode(img_b64)
    with open(p, "wb") as f:
        f.write(img_bytes)

    return str(p)

# 4. CLI loop
if __name__ == "__main__":
    print("Smart Librarian Chat – scrie ce carte vrei!")
    while True:
        q = input("\n👤 Tu: ")
        if q.lower() in ["exit", "quit"]:
            break

        # Filtru de limbaj nepotrivit: nu trimite mai departe la RAG/LLM
        if is_offensive(q):
            print("Te rog să folosești un limbaj respectuos. Sunt aici să te ajut cu recomandări de cărți")
            continue

        answer = run_chat(q)
        print("", answer)

        choice = input("Vrei versiune audio (mp3) a recomandării? [y/N]: ").strip().lower()
        if choice in ("y", "yes", "da", "d"):
            from datetime import datetime

            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            voice = os.getenv("TTS_VOICE", "alloy")
            out_path = f"tts/recomandare_{ts}.mp3"
            try:
                path = text_to_speech_openai(answer, out_path=out_path, voice=voice)
                print(f"🎧 Audio salvat: {path}")
                if not try_play(path):
                    print("(Dacă nu s-a redat automat, deschide manual fișierul indicat.)")
            except Exception as e:
                print(f"Nu am reușit să generez/redau audio: {e}")
            choice_img = input("Vrei să generez și o imagine reprezentativă? [y/N]: ").strip().lower()
            if choice_img in ("y", "yes", "da", "d"):
                try:
                    img_model = os.getenv("IMG_MODEL", "gpt-image-1")
                    img_size = os.getenv("IMG_SIZE", "1024x1024")
                    img_path = generate_image_for_recommendation(answer, model=img_model, size=img_size)
                    print(f"Imagine salvată: {img_path}")
                    if not try_open_file(img_path):
                        print("(Dacă nu s-a deschis automat, deschide manual fișierul indicat.)")
                except Exception as e:
                    print(f"Nu am reușit să generez/deschid imaginea: {e}")


