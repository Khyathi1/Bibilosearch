
import os
import json
import csv

BASE = os.path.dirname(os.path.abspath(__file__))
EVAL_DIR = os.path.join(BASE, "evaluation")

with open(
    os.path.join(EVAL_DIR, "queries.json"),
    encoding="utf-8"
) as f:
    queries = json.load(f)

with open(
    os.path.join(EVAL_DIR, "retrieval_rankings.json"),
    encoding="utf-8"
) as f:
    rankings = json.load(f)

output_path = os.path.join(
    EVAL_DIR,
    "human_judgment_pool.csv"
)

rows = []

for query_id, query_info in queries.items():

    pooled_books = {}

    for system in ["BM25", "Dense"]:

        key = f"{query_id}_{system}"

        for result in rankings[key]:

            book_id = result["book_id"]

            if book_id not in pooled_books:
                pooled_books[book_id] = {
                    "query_id": query_id,
                    "query": query_info["query"],
                    "book_id": book_id,
                    "book_title": result["book_title"],
                    "bm25_rank": "",
                    "dense_rank": "",
                    "relevance_grade": ""
                }

            pooled_books[book_id][
                "bm25_rank" if system == "BM25" else "dense_rank"
            ] = result["rank"]

    rows.extend(pooled_books.values())

fieldnames = [
    "query_id",
    "query",
    "book_id",
    "book_title",
    "bm25_rank",
    "dense_rank",
    "relevance_grade"
]

with open(
    output_path,
    "w",
    newline="",
    encoding="utf-8-sig"
) as f:

    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)

print("Human judgment pool created!")
print("Unique query-book pairs:", len(rows))
print("Output:", output_path)
