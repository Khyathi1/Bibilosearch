
import os
import json
from dotenv import load_dotenv
from pymongo import MongoClient

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

BASE = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE, ".env"))

client = MongoClient(os.getenv("MONGODB_URI"))
collection = client[
    os.getenv("DB_NAME", "bibliosearch")
][
    os.getenv("COLLECTION_NAME", "books")
]

OUTPUT_DIR = os.path.join(BASE, "evaluation")
os.makedirs(OUTPUT_DIR, exist_ok=True)


# --------------------------------------------------
# FIXED EVALUATION QUERIES
# --------------------------------------------------

EVALUATION_QUERIES = {
    "Q1": {
        "query": "Exploring ancient civilizations and discovering hidden secrets",
        "target_keywords": [
            "ancient civilizations", "exploration", "discovery"
        ]
    },
    "Q2": {
        "query": "A dangerous wilderness journey involving survival and adventure",
        "target_keywords": [
            "survival", "adventure", "forests"
        ]
    },
    "Q3": {
        "query": "Artificial intelligence, robotics, and computing technology",
        "target_keywords": [
            "artificial intelligence", "robotics", "computing"
        ]
    },
    "Q4": {
        "query": "A mystery involving missing records, hidden clues, and investigation",
        "target_keywords": [
            "missing records", "hidden clues", "investigation"
        ]
    },
    "Q5": {
        "query": "Political power, governance, diplomacy, and leadership",
        "target_keywords": [
            "governance", "diplomacy", "leadership"
        ]
    },
    "Q6": {
        "query": "Magical kingdoms and mythical creatures in a fantasy world",
        "target_keywords": [
            "ancient magic", "enchanted kingdoms", "mythical creatures"
        ]
    },
    "Q7": {
        "query": "Relationships, family, and forbidden love",
        "target_keywords": [
            "relationships", "family", "inequality"
        ]
    },
    "Q8": {
        "query": "Historical empires, ancient societies, and cultural history",
        "target_keywords": [
            "ancient civilizations", "cultural history", "historical"
        ]
    },
    "Q9": {
        "query": "Scientific discoveries involving astronomy, biology, and ecology",
        "target_keywords": [
            "astronomy", "biology", "ecology"
        ]
    },
    "Q10": {
        "query": "Ocean exploration, coastal towns, and marine wildlife",
        "target_keywords": [
            "oceans", "coastal towns", "wildlife"
        ]
    }
}


# --------------------------------------------------
# BUILD METADATA-BASED RELEVANCE JUDGMENTS
# --------------------------------------------------

print("Loading book metadata...")

documents = list(
    collection.find(
        {},
        {
            "_id": 0,
            "book_id": 1,
            "book_title": 1,
            "keywords": 1
        }
    )
)

qrels = {}

for query_id, query_info in EVALUATION_QUERIES.items():

    target_keywords = set(query_info["target_keywords"])
    relevant_books = {}

    for document in documents:
        book_id = document.get("book_id")

        book_keywords = {
            str(keyword).strip().lower()
            for keyword in document.get("keywords", [])
        }

        matched_keywords = book_keywords.intersection(
            target_keywords
        )

        # Grade 2 = at least one exact target-keyword match.
        if matched_keywords:
            relevant_books[book_id] = 2

    qrels[query_id] = relevant_books

    print(
        f"{query_id}: {len(relevant_books)} relevant books "
        f"out of {len(documents)}"
    )


# --------------------------------------------------
# SAVE REPRODUCIBLE EVALUATION FILES
# --------------------------------------------------

queries_path = os.path.join(OUTPUT_DIR, "queries.json")
qrels_path = os.path.join(OUTPUT_DIR, "qrels.json")

with open(queries_path, "w", encoding="utf-8") as file:
    json.dump(EVALUATION_QUERIES, file, indent=4)

with open(qrels_path, "w", encoding="utf-8") as file:
    json.dump(qrels, file, indent=4)

print("\nEvaluation files created:")
print(queries_path)
print(qrels_path)

print("\nTotal queries:", len(EVALUATION_QUERIES))
print("Total books:", len(documents))

client.close()
