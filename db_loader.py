# db_loader.py
import os, json, shutil
from dotenv import load_dotenv
import chromadb
import chromadb.utils.embedding_functions as embedding_functions
from chromadb import PersistentClient

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
assert OPENAI_API_KEY, "OPENAI_API_KEY lipsă (verifică .env)"

persist_path = os.path.abspath("./chroma_db")

if os.path.exists(persist_path):
    shutil.rmtree(persist_path)

chroma_client = PersistentClient(path=persist_path)

openai_ef = embedding_functions.OpenAIEmbeddingFunction(
    api_key=OPENAI_API_KEY,
    model_name="text-embedding-3-small"
)

collection = chroma_client.get_or_create_collection(
    name="book_summaries",
    embedding_function=openai_ef
)

# incarcă JSON
with open("book_summaries_normalized.json", "r", encoding="utf-8") as f:
    records = json.load(f)

documents, ids, metadatas = [], [], []
for r in records:
    documents.append(r["text"])
    ids.append(r["id"])
    themes_raw = r["metadata"]["themes"]

    if isinstance(themes_raw, list):
        themes_norm = ", ".join(themes_raw)
    elif isinstance(themes_raw, str):
        themes_norm = themes_raw
    else:
        themes_norm = str(themes_raw)


    themes_norm = themes_norm.replace("_", " ").strip()

    metadatas.append({
        "title": r["metadata"]["title"],
        "summary": r["metadata"]["summary"],
        "themes": themes_norm,
        "language": r["metadata"].get("language", "en")
    })

collection.add(documents=documents, metadatas=metadatas, ids=ids)

print(f"Loaded {len(documents)} documents into Chroma collection 'book_summaries'")
