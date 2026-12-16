
import os
import json
import csv
import time
import statistics

from search import search_books
from bm25_search import search_bm25


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

BASE = os.path.dirname(os.path.abspath(__file__))
EVAL_DIR = os.path.join(BASE, "evaluation")

TOP_K = 10
RECALL_K = 5
REPEATS = 5

with open(
    os.path.join(EVAL_DIR, "queries.json"),
    "r",
    encoding="utf-8"
) as file:
    queries = json.load(file)

with open(
    os.path.join(EVAL_DIR, "qrels.json"),
    "r",
    encoding="utf-8"
) as file:
    qrels = json.load(file)


# --------------------------------------------------
# METRIC CALCULATIONS
# --------------------------------------------------

def calculate_recall_at_5(results, relevant):
    if not relevant:
        return 0.0

    retrieved = {
        result["book_id"]
        for result in results[:RECALL_K]
    }

    relevant_retrieved = retrieved.intersection(relevant)

    return len(relevant_retrieved) / len(relevant)


def calculate_mrr_at_10(results, relevant):
    for rank, result in enumerate(results[:TOP_K], start=1):
        if result["book_id"] in relevant:
            return 1.0 / rank

    return 0.0


def calculate_ndcg_at_10(results, relevant_grades):
    dcg = 0.0

    for rank, result in enumerate(results[:TOP_K], start=1):
        grade = relevant_grades.get(result["book_id"], 0)

        if grade > 0:
            dcg += (2 ** grade - 1) / (
                __import__("math").log2(rank + 1)
            )

    ideal_grades = sorted(
        relevant_grades.values(),
        reverse=True
    )[:TOP_K]

    idcg = sum(
        (2 ** grade - 1) / __import__("math").log2(rank + 1)
        for rank, grade in enumerate(ideal_grades, start=1)
    )

    return dcg / idcg if idcg > 0 else 0.0


# --------------------------------------------------
# RETRIEVAL FUNCTIONS
# --------------------------------------------------

def run_bm25(query):
    return search_bm25(query, top_k=TOP_K)


def run_dense(query):
    return search_books(query, top_k=TOP_K)


# --------------------------------------------------
# WARM-UP
# --------------------------------------------------

print("\nWarming up BM25...")
run_bm25(queries["Q1"]["query"])

print("\nWarming up dense retrieval...")
run_dense(queries["Q1"]["query"])

print("\nBoth systems are ready.")


# --------------------------------------------------
# EXPERIMENT
# --------------------------------------------------

all_results = []
rankings = {}

systems = {
    "BM25": run_bm25,
    "Dense": run_dense
}

for query_id, query_info in queries.items():

    query_text = query_info["query"]

    relevant_grades = {
        book_id: int(grade)
        for book_id, grade in qrels[query_id].items()
    }

    relevant_ids = set(relevant_grades.keys())

    print(f"\nEvaluating {query_id}: {query_text}")

    for system_name, search_function in systems.items():

        # Repeat retrieval to obtain a more stable latency estimate.
        latency_values = []
        results = None

        for _ in range(REPEATS):
            start = time.perf_counter()

            results = search_function(query_text)

            elapsed_ms = (
                time.perf_counter() - start
            ) * 1000

            latency_values.append(elapsed_ms)

        median_latency = statistics.median(latency_values)

        recall = calculate_recall_at_5(
            results,
            relevant_ids
        )

        mrr = calculate_mrr_at_10(
            results,
            relevant_ids
        )

        ndcg = calculate_ndcg_at_10(
            results,
            relevant_grades
        )

        row = {
            "query_id": query_id,
            "query": query_text,
            "system": system_name,
            "recall_at_5": recall,
            "mrr_at_10": mrr,
            "ndcg_at_10": ndcg,
            "median_latency_ms": median_latency
        }

        all_results.append(row)

        rankings[f"{query_id}_{system_name}"] = [
            {
                "rank": rank,
                "book_id": result["book_id"],
                "book_title": result["book_title"],
                "score": result["score"]
            }
            for rank, result in enumerate(results, start=1)
        ]

        print(
            f"{system_name}: "
            f"Recall@5={recall:.4f}, "
            f"MRR@10={mrr:.4f}, "
            f"nDCG@10={ndcg:.4f}, "
            f"Latency={median_latency:.2f} ms"
        )


# --------------------------------------------------
# SAVE PER-QUERY RESULTS
# --------------------------------------------------

results_path = os.path.join(
    EVAL_DIR,
    "comparison_results.csv"
)

with open(
    results_path,
    "w",
    newline="",
    encoding="utf-8"
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=list(all_results[0].keys())
    )

    writer.writeheader()
    writer.writerows(all_results)


# --------------------------------------------------
# SUMMARY RESULTS
# --------------------------------------------------

summary = {}

for system_name in systems:

    system_rows = [
        row for row in all_results
        if row["system"] == system_name
    ]

    summary[system_name] = {
        "recall_at_5": statistics.mean(
            row["recall_at_5"] for row in system_rows
        ),
        "mrr_at_10": statistics.mean(
            row["mrr_at_10"] for row in system_rows
        ),
        "ndcg_at_10": statistics.mean(
            row["ndcg_at_10"] for row in system_rows
        ),
        "median_latency_ms": statistics.median(
            row["median_latency_ms"] for row in system_rows
        )
    }


summary_path = os.path.join(
    EVAL_DIR,
    "comparison_summary.json"
)

with open(
    summary_path,
    "w",
    encoding="utf-8"
) as file:
    json.dump(summary, file, indent=4)


rankings_path = os.path.join(
    EVAL_DIR,
    "retrieval_rankings.json"
)

with open(
    rankings_path,
    "w",
    encoding="utf-8"
) as file:
    json.dump(rankings, file, indent=4)


# --------------------------------------------------
# DISPLAY FINAL COMPARISON
# --------------------------------------------------

print("\n" + "=" * 75)
print("FINAL BM25 VS DENSE RETRIEVAL COMPARISON")
print("=" * 75)

print(
    f"{'Metric':<25}"
    f"{'BM25':>18}"
    f"{'Dense':>18}"
)

for metric in [
    "recall_at_5",
    "mrr_at_10",
    "ndcg_at_10",
    "median_latency_ms"
]:

    print(
        f"{metric:<25}"
        f"{summary['BM25'][metric]:>18.4f}"
        f"{summary['Dense'][metric]:>18.4f}"
    )

print("\nFiles saved:")
print(results_path)
print(summary_path)
print(rankings_path)
