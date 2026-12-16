
from search import search_books

query = "A story about exploring ancient civilizations and discovering hidden secrets"

results = search_books(query, top_k=10)

print("\nDENSE SEARCH RESULTS")
print("=" * 70)

for rank, result in enumerate(results, start=1):
    print(f"\nRank: {rank}")
    print("Book:", result["book_title"])
    print("Author:", result["author"])
    print("Genre:", result["genre"])
    print("Vector score:", round(result["score"], 4))
