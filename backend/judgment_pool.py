
import os
import json
import csv

from dotenv import load_dotenv
from pymongo import MongoClient


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

BASE = os.path.dirname(os.path.abspath(__file__))
EVAL_DIR = os.path.join(BASE, "evaluation")

QUERIES_PATH = os.path.join(EVAL_DIR, "queries.json")
RANKINGS_PATH = os.path.join(EVAL_DIR, "retrieval_rankings.json")
OUTPUT_PATH = os.path.join(EVAL_DIR, "human_judgment_pool.csv")


# --------------------------------------------------
# LOAD EVALUATION INPUTS
# --------------------------------------------------

with open(QUERIES_PATH, "r", encoding="utf-8") as file:
    queries = json.load(file)

with open(RANKINGS_PATH, "r", encoding="utf-8") as file:
    rankings = json.load(file)


# --------------------------------------------------
# CONNECT TO MONGODB
# --------------------------------------------------

load_dotenv(os.path.join(BASE, ".env"))

mongodb_uri = os.getenv("MONGODB_URI")

if not mongodb_uri:
    raise RuntimeError("MONGODB_URI is missing from backend/.env")

client = MongoClient(
    mongodb_uri,
    serverSelectionTimeoutMS=20000
)

db_name = os.getenv("DB_NAME", "bibliosearch")
collection_name = os.getenv("COLLECTION_NAME", "books")

collection = client[db_name][collection_name]


# --------------------------------------------------
# BUILD HUMAN-JUDGMENT POOL
# --------------------------------------------------

rows = []

try:
    for query_id, query_info in queries.items():

        # Store each unique book only once per query.
        pooled_books = {}

        for system in ("BM25", "Dense"):

            ranking_key = f"{query_id}_{system}"

            if ranking_key not in rankings:
                raise KeyError(
                    f"Missing ranking: {ranking_key}"
                )

            for result in rankings[ranking_key]:

                book_id = result.get("book_id")

                if not book_id:
                    continue

                if book_id not in pooled_books:

                    # Retrieve book metadata from MongoDB.
                    metadata = collection.find_one(
                        {"book_id": book_id},
                        {
                            "_id": 0,
                            "book_id": 1,
                            "book_title": 1,
                            "genre": 1,
                            "description": 1,
                            "keywords": 1,
                            "chunk_text": 1
                        }
                    ) or {}

                    keywords = metadata.get("keywords", [])

                    if not isinstance(keywords, list):
                        keywords = [str(keywords)]

                    pooled_books[book_id] = {
                        "query_id": query_id,
                        "query": query_info["query"],
                        "book_id": book_id,

                        "book_title": metadata.get(
                            "book_title",
                            result.get("book_title", "")
                        ),

                        "genre": metadata.get("genre", ""),

                        "description": metadata.get(
                            "description", ""
                        ),

                        "keywords": ", ".join(
                            str(keyword)
                            for keyword in keywords
                        ),

                        "chunk_text": metadata.get(
                            "chunk_text", ""
                        ),

                        "bm25_rank": "",
                        "dense_rank": "",
                        "relevance_grade": ""
                    }

                # Record the ranking from each system.
                rank_field = (
                    "bm25_rank"
                    if system == "BM25"
                    else "dense_rank"
                )

                pooled_books[book_id][rank_field] = (
                    result.get("rank", "")
                )

        rows.extend(pooled_books.values())

finally:
    client.close()


# --------------------------------------------------
# SAVE CSV
# --------------------------------------------------

fieldnames = [
    "query_id",
    "query",
    "book_id",
    "book_title",
    "genre",
    "description",
    "keywords",
    "chunk_text",
    "bm25_rank",
    "dense_rank",
    "relevance_grade"
]

os.makedirs(EVAL_DIR, exist_ok=True)

with open(
    OUTPUT_PATH,
    "w",
    newline="",
    encoding="utf-8-sig"
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=fieldnames
    )

    writer.writeheader()
    writer.writerows(rows)


# --------------------------------------------------
# SUMMARY
# --------------------------------------------------

print("\nHuman judgment pool created successfully!")

print("Unique query-book pairs:", len(rows))
print("Total queries:", len(queries))

print("\nOutput file:")
print(OUTPUT_PATH)

print("\nRelevance grading instructions:")
print("0 = Not relevant")
print("1 = Partially relevant")
print("2 = Highly relevant")
