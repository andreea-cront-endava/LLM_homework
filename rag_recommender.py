import os
import chromadb
import chromadb.utils.embedding_functions as embedding_functions
from dotenv import load_dotenv

persist_path = os.path.abspath("./chroma_db")
openai_api_key = os.getenv("OPENAI_API_KEY")


openai_ef = embedding_functions.OpenAIEmbeddingFunction(
    api_key=openai_api_key,
    model_name="text-embedding-3-small"
)

# creare client și colecția cu embedding funcțional
chroma_client = chromadb.Client(
    settings=chromadb.config.Settings(persist_directory=persist_path)
)
collection = chroma_client.get_or_create_collection(
    name="book_summaries",
    embedding_function=openai_ef
)
print("count =", collection.count())


# Funcția care caută cărți potrivite pe baza cererii
def recommend_books(user_input: str, k: int = 1) -> list[dict]:
    results = collection.query(
        query_texts=[user_input],
        n_results=k
    )

    recommendations = []
    for doc, meta in zip(results['documents'][0], results['metadatas'][0]):
        recommendations.append({
            "title": meta['title'],
            "themes": meta['themes'],
            "summary": meta['summary'],
            "match_text": doc
        })

    return recommendations

print(" Colecția are", collection.count(), "documente")
docs = collection.peek()
print("Primul document:\n", docs["documents"][0])

