# main_cli.py

from sentence_transformers import SentenceTransformer
import json
import chromadb

client = chromadb.PersistentClient(path="vector_store")

collection = client.get_or_create_collection(name="books")

# incarcam modelul pentru embeddings
model = SentenceTransformer("all-MiniLM-L6-v2")

# incarcam cartea completă pentru afișare rezumat scurt
with open("data/book_summaries.json", "r", encoding="utf-8") as f:
    all_books = json.load(f)

# Creează un index pentru titlu
book_lookup = {book["title"]: book for book in all_books}

print("Bun venit la Smart Librarian!")
print("Scrie o întrebare (ex: Vreau o carte despre magie și prietenie)")
print("Scrie 'exit' pentru a ieși.\n")

while True:
    user_input = input("Tu: ")

    if user_input.lower() in ['exit', 'quit']:
        print("La revedere!")
        break

    # Embedding pentru întrebare
    query_embedding = model.encode(user_input).tolist()

    # Căutare în vector store
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=3  # caută top 3 potriviri
    )

    found = False

    # parcurge toate rezultatele posibile
    for i in range(len(results['metadatas'][0])):
        match = results['metadatas'][0][i]
        title = match['title']
        themes = match['themes']

        if title in book_lookup:
            summary = book_lookup[title]['summary']

            print(f"\nSmart Librarian recomandă:")
            print(f"*{title}*")
            print(f" {summary}")
            print(f" Tematici: {themes}")


            from summarize_tool import get_summary_by_title

            detailed = get_summary_by_title(title)
            print(f"\n🧾 Rezumat detaliat:\n{detailed}\n")

            found = True
            break

    if not found:
        print("Nu am găsit nicio potrivire relevantă. Încearcă altă formulare.\n")
