
import os
import re
from functools import lru_cache

from dotenv import load_dotenv
from pymongo import MongoClient
from sentence_transformers import SentenceTransformer

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

BASE = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE, ".env"))

MONGODB_URI = os.getenv("MONGODB_URI")
DB_NAME = os.getenv("DB_NAME", "bibliosearch")
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "books")
MODEL_NAME = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
INDEX_NAME = os.getenv("VECTOR_INDEX", "book_vector_index")

if not MONGODB_URI:
    raise RuntimeError("MONGODB_URI is missing from backend/.env")

client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=20000)
collection = client[DB_NAME][COLLECTION_NAME]


# Load the embedding model once and reuse it.
@lru_cache(maxsize=1)
def get_model():
    print("Loading embedding model...", flush=True)
    model = SentenceTransformer(MODEL_NAME)
    print("Embedding model ready.", flush=True)
    return model


# --------------------------------------------------
# BUILD METADATA FILTER
# --------------------------------------------------

def build_filter(
    genres=None,
    author=None,
    year_min=None,
    year_max=None,
    reading_levels=None,
    keywords=None,
    title=None
):
    conditions = []

    # Multiple genres: OR within genre.
    if genres:
        conditions.append({"genre": {"$in": genres}})

    # One selected author.
    if author:
        conditions.append({"author": {"$eq": author}})

    # Publication year range.
    year_filter = {}

    if year_min is not None:
        year_filter["$gte"] = year_min

    if year_max is not None:
        year_filter["$lte"] = year_max

    if year_filter:
        conditions.append({"year_published": year_filter})

    # Multiple reading levels: OR within reading level.
    if reading_levels:
        conditions.append({
            "reading_level": {"$in": reading_levels}
        })

    # Match any selected keyword.
    if keywords:
        conditions.append({
            "keywords": {"$in": keywords}
        })

    # Exact title filter.
    if title:
        conditions.append({"book_title": {"$eq": title}})

    if not conditions:
        return None

    if len(conditions) == 1:
        return conditions[0]

    return {"$and": conditions}


# --------------------------------------------------
# FORMAT RESULTS
# --------------------------------------------------

def format_result(document, score=None):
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
        "score": score
    }


# --------------------------------------------------
# EXACT TITLE SEARCH
# --------------------------------------------------

def search_by_title(title, filters=None, top_k=10):
    filters = filters or {}

    metadata_filter = build_filter(
        genres=filters.get("genres"),
        author=filters.get("author"),
        year_min=filters.get("year_min"),
        year_max=filters.get("year_max"),
        reading_levels=filters.get("reading_levels"),
        keywords=filters.get("keywords")
    )

    # Escape title text so it is treated literally.
    title_condition = {
        "book_title": {
            "$regex": "^" + re.escape(title.strip()) + "$",
            "$options": "i"
        }
    }

    if metadata_filter:
        mongo_filter = {
            "$and": [metadata_filter, title_condition]
        }
    else:
        mongo_filter = title_condition

    cursor = collection.find(mongo_filter).sort(
        [("chunk_index", 1)]
    )

    results = []
    seen = set()

    for document in cursor:
        book_id = document.get("book_id") or document.get("book_title")

        if book_id in seen:
            continue

        seen.add(book_id)
        results.append(format_result(document))

        if len(results) >= top_k:
            break

    return results


# --------------------------------------------------
# SEMANTIC SEARCH
# --------------------------------------------------

def search_books(
    query,
    filters=None,
    top_k=10
):
    filters = filters or {}
    query = (query or "").strip()

    top_k = max(1, min(int(top_k), 100))

    # Title-only search does not require vector embeddings.
    if not query:
        if filters.get("title"):
            return search_by_title(
                filters["title"],
                filters,
                top_k
            )
        raise ValueError("Enter a semantic query or a book title.")

    model = get_model()

    query_vector = model.encode(
        query,
        convert_to_numpy=True
    ).tolist()

    metadata_filter = build_filter(
        genres=filters.get("genres"),
        author=filters.get("author"),
        year_min=filters.get("year_min"),
        year_max=filters.get("year_max"),
        reading_levels=filters.get("reading_levels"),
        keywords=filters.get("keywords"),
        title=filters.get("title")
    )

    # Retrieve more chunks than books because multiple chunks
    # can belong to the same book.
    candidate_limit = max(top_k * 10, 100)

    vector_stage = {
        "$vectorSearch": {
            "index": INDEX_NAME,
            "path": "embedding",
            "queryVector": query_vector,
            "numCandidates": min(candidate_limit * 10, 10000),
            "limit": candidate_limit
        }
    }

    if metadata_filter:
        vector_stage["$vectorSearch"]["filter"] = metadata_filter

    pipeline = [
        vector_stage,
        {
            "$project": {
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
                "chunk_index": 1,
                "score": {"$meta": "vectorSearchScore"}
            }
        }
    ]

    documents = list(collection.aggregate(pipeline))

    # Keep the highest-ranked chunk for each book.
    results = []
    seen_books = set()

    for document in documents:
        book_id = document.get("book_id") or document.get("book_title")

        if book_id in seen_books:
            continue

        seen_books.add(book_id)

        results.append(
            format_result(
                document,
                score=document.get("score")
            )
        )

        if len(results) >= top_k:
            break

    return results
