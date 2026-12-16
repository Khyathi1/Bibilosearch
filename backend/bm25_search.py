
import os
import re
from functools import lru_cache

from dotenv import load_dotenv
from pymongo import MongoClient
from rank_bm25 import BM25Okapi


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

BASE = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE, ".env"))

MONGODB_URI = os.getenv("MONGODB_URI")
DB_NAME = os.getenv("DB_NAME", "bibliosearch")
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "books")

if not MONGODB_URI:
    raise RuntimeError("MONGODB_URI is missing from backend/.env")

client = MongoClient(
    MONGODB_URI,
    serverSelectionTimeoutMS=20000
)
collection = client[DB_NAME][COLLECTION_NAME]


# --------------------------------------------------
# TOKENIZATION
# --------------------------------------------------

def tokenize(text):
    """Lowercase text and extract word tokens."""
    return re.findall(r"\b[a-z0-9]+\b", (text or "").lower())


# --------------------------------------------------
# LOAD CORPUS AND BUILD BM25 INDEX
# --------------------------------------------------

@lru_cache(maxsize=1)
def get_bm25_index():
    print("Loading corpus for BM25...", flush=True)

    documents = list(
        collection.find(
            {},
            {
                "_id": 0,
                "book_id": 1,
                "book_title": 1,
                "author": 1,
                "genre": 1,
                "year_published": 1,
                "reading_level": 1,
                "language": 1,
                "description": 1,
                "keywords": 1,
                "chunk_text": 1,
                "chunk_index": 1
            }
        )
    )

    if not documents:
        raise RuntimeError("No documents found in MongoDB.")

    # Sort deterministically so document positions remain stable.
    documents.sort(
        key=lambda d: (
            str(d.get("book_id", "")),
            int(d.get("chunk_index", 0))
        )
    )

    tokenized_corpus = [
        tokenize(document.get("chunk_text", ""))
        for document in documents
    ]

    bm25 = BM25Okapi(tokenized_corpus)

    print(f"BM25 index ready: {len(documents)} chunks.", flush=True)

    return documents, bm25


# --------------------------------------------------
# FORMAT RESULTS
# --------------------------------------------------

def format_result(document, score):
    return {
        "book_id": document.get("book_id"),
        "book_title": document.get("book_title"),
        "author": document.get("author"),
        "genre": document.get("genre"),
        "year_published": document.get("year_published"),
        "reading_level": document.get("reading_level"),
        "language": document.get("language"),
        "description": document.get("description"),
        "keywords": document.get("keywords", []),
        "chunk_text": document.get("chunk_text"),
        "chunk_index": document.get("chunk_index"),
        "score": float(score)
    }


# --------------------------------------------------
# BM25 SEARCH
# --------------------------------------------------

def search_bm25(query, top_k=10):
    query = (query or "").strip()

    if not query:
        raise ValueError("Enter a search query.")

    top_k = max(1, min(int(top_k), 100))

    documents, bm25 = get_bm25_index()

    query_tokens = tokenize(query)

    if not query_tokens:
        return []

    scores = bm25.get_scores(query_tokens)

    # Rank all chunks by descending BM25 score.
    ranked_indices = sorted(
        range(len(scores)),
        key=lambda i: scores[i],
        reverse=True
    )

    results = []
    seen_books = set()

    for index in ranked_indices:
        document = documents[index]
        book_id = document.get("book_id") or document.get("book_title")

        if book_id in seen_books:
            continue

        seen_books.add(book_id)

        results.append(
            format_result(
                document,
                score=scores[index]
            )
        )

        if len(results) >= top_k:
            break

    return results


# --------------------------------------------------
# MANUAL TEST
# --------------------------------------------------

if __name__ == "__main__":
    test_query = "A story about exploring ancient civilizations and discovering hidden secrets"

    results = search_bm25(test_query, top_k=10)

    print("\nBM25 SEARCH RESULTS")
    print("=" * 70)

    for rank, result in enumerate(results, start=1):
        print(f"\nRank: {rank}")
        print("Book:", result["book_title"])
        print("Author:", result["author"])
        print("Genre:", result["genre"])
        print("BM25 score:", round(result["score"], 4))
