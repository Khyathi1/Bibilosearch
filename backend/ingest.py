
import os
import csv
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient
from sentence_transformers import SentenceTransformer

# ---------------- CONFIGURATION ----------------

BASE = Path(__file__).resolve().parent
load_dotenv(BASE / ".env")

URI = os.getenv("MONGODB_URI")
DB = os.getenv("DB_NAME", "bibliosearch")
COL = os.getenv("COLLECTION_NAME", "books")
MODEL_NAME = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")

DATA_DIR = BASE / "ingestion"
BOOKS_DIR = DATA_DIR / "books"
METADATA_FILE = DATA_DIR / "metadata.csv"

CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "500"))
OVERLAP = int(os.getenv("CHUNK_OVERLAP", "50"))


# ---------------- CHUNKING ----------------

def split_chunks(text):
    if CHUNK_SIZE <= 0 or OVERLAP < 0 or OVERLAP >= CHUNK_SIZE:
        raise ValueError("Invalid chunk configuration")

    words = text.split()
    step = CHUNK_SIZE - OVERLAP

    return [
        chunk
        for i in range(0, len(words), step)
        if len(chunk := " ".join(words[i:i + CHUNK_SIZE]).strip()) > 100
    ]


# ---------------- INGESTION ----------------

def main():

    if not URI:
        raise RuntimeError("MONGODB_URI missing from backend/.env")

    files = sorted(BOOKS_DIR.glob("*.txt"))

    if not files:
        raise RuntimeError(f"No book files found in {BOOKS_DIR}")

    with METADATA_FILE.open(
        encoding="utf-8-sig", newline=""
    ) as file:
        reader = csv.DictReader(file)
        metadata = {row["filename"]: row for row in reader}

    required = {
        "filename", "book_id", "book_title", "author",
        "genre", "year_published", "reading_level",
        "language", "description", "keywords", "is_synthetic"
    }

    with METADATA_FILE.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        missing_columns = required - set(reader.fieldnames or [])

    if missing_columns:
        raise ValueError(f"Missing metadata columns: {missing_columns}")

    missing = [p.name for p in files if p.name not in metadata]

    if missing:
        raise ValueError(f"Missing metadata for: {missing[:5]}")

    print("=" * 50)
    print("BIBLIOSEARCH INGESTION")
    print("=" * 50)
    print("Books discovered:", len(files))
    print("Metadata records:", len(metadata))
    print("Database:", DB)
    print("Collection:", COL)

    client = MongoClient(URI, serverSelectionTimeoutMS=20000)

    try:
        client.admin.command("ping")
        collection = client[DB][COL]

        print("\nMongoDB Atlas connected!")

        print("\nLoading embedding model...")
        model = SentenceTransformer(MODEL_NAME)
        print("Embedding model ready!")

        # Explicit confirmation before deleting existing data
        confirmation = f"DELETE {DB}.{COL}"

        print("\nWARNING: Existing collection and its indexes will be deleted.")

        answer = input(
            f'Type "{confirmation}" to continue: '
        ).strip()

        if answer != confirmation:
            print("Cancelled. No data deleted.")
            return

        collection.drop()
        print("\nExisting collection deleted.")
        print("Starting fresh ingestion...\n")

        total_chunks = 0
        successful = 0
        errors = []

        for number, path in enumerate(files, start=1):

            meta = metadata[path.name]

            print(
                f"\n[{number}/{len(files)}] {meta['book_title']}",
                flush=True
            )

            try:
                text = path.read_text(
                    encoding="utf-8",
                    errors="ignore"
                )

                pieces = split_chunks(text)

                if not pieces:
                    print("Skipped: no usable text.")
                    continue

                embeddings = model.encode(
                    pieces,
                    batch_size=32,
                    show_progress_bar=False,
                    convert_to_numpy=True
                )

                documents = []

                for index, (piece, vector) in enumerate(
                    zip(pieces, embeddings)
                ):

                    documents.append({
                        "book_id": meta["book_id"],
                        "book_title": meta["book_title"],
                        "author": meta["author"],
                        "genre": meta["genre"],
                        "year_published": int(meta["year_published"]),
                        "reading_level": meta["reading_level"],
                        "language": meta["language"],
                        "description": meta["description"],
                        "keywords": [
                            x.strip()
                            for x in meta["keywords"].split(";")
                            if x.strip()
                        ],
                        "is_synthetic": (
                            str(meta["is_synthetic"]).lower() == "true"
                        ),
                        "source_file": path.name,
                        "chunk_index": index,
                        "chunk_text": piece,
                        "embedding": vector.tolist()
                    })

                for start in range(0, len(documents), 250):
                    collection.insert_many(
                        documents[start:start + 250],
                        ordered=True
                    )

                total_chunks += len(documents)
                successful += 1

                print(
                    f"Inserted {len(documents)} chunks | "
                    f"Total: {total_chunks:,}",
                    flush=True
                )

            except Exception as error:
                errors.append((path.name, str(error)))
                print(f"ERROR: {error}", flush=True)

        # ---------------- SUMMARY ----------------

        print("\n" + "=" * 50)
        print("INGESTION SUMMARY")
        print("=" * 50)

        print("Books discovered:", len(files))
        print("Books processed:", successful)
        print("Books with errors:", len(errors))
        print("Chunks inserted:", total_chunks)
        print("Atlas documents:", collection.count_documents({}))
        print("Unique books:", len(collection.distinct("book_title")))

        if errors:
            print("\nFiles with errors:")
            for filename, error in errors:
                print(filename, error)

        print("\nIMPORTANT:")
        print("Recreate the Atlas Vector Search index.")
        print("Vector field: embedding")
        print("Dimensions: 384")
        print("Similarity: cosine")
        print("Wait for index status READY.")

    finally:
        client.close()


if __name__ == "__main__":
    main()
