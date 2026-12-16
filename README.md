<div align="center">

# 📖 Bibliosearch

**Semantic book search powered by RAG, MongoDB Atlas Vector Search, and local embeddings.**

Search 110 classic books by meaning, theme, or feeling — not just keywords.

[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18-61DAFB?style=flat-square&logo=react&logoColor=black)](https://reactjs.org)
[![MongoDB](https://img.shields.io/badge/MongoDB-Atlas-47A248?style=flat-square&logo=mongodb&logoColor=white)](https://mongodb.com/atlas)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)](LICENSE)

</div>

---

# BiblioSearch

BiblioSearch is a full-stack semantic book search application. It embeds natural-language queries with a local Sentence Transformers model, searches chunk embeddings in MongoDB Atlas Vector Search, and presents the best matching book with its metadata and source excerpt.

The repository includes a React interface, a FastAPI backend, a synthetic 1,000-book test corpus, ingestion tooling, and retrieval evaluation scripts.

| Query | Returns |
|---|---|
| *"a journey through the underworld"* | The Divine Comedy, The Odyssey, Beowulf |
| *"forbidden love and social class"* | Pride and Prejudice, Anna Karenina, Jane Eyre |
| *"sea monsters and ocean adventure"* | 20,000 Leagues, Moby Dick, The Odyssey |
| *"political power and corruption"* | The Prince, The Republic, Crime and Punishment |

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                       React Frontend                        │
│        Search Bar · Filter Panel · Book Result Cards        │
└───────────────────────────┬─────────────────────────────────┘
                            │ HTTP POST /search
┌───────────────────────────▼─────────────────────────────────┐
│                     FastAPI Backend                         │
│                   main.py · CORS enabled                    │
└───────────────────────────┬─────────────────────────────────┘
                            │
              ┌─────────────▼──────────────┐
              │  sentence-transformers     │
              │  all-MiniLM-L6-v2 (local)  │
              │  384-dim embeddings        │
              └─────────────┬──────────────┘
                            │ cosine similarity
┌───────────────────────────▼─────────────────────────────────┐
│                MongoDB Atlas Vector Search                  │
│        29,281 chunk embeddings · metadata filters           │
│        genre · year · reading level · author · language     │
└─────────────────────────────────────────────────────────────┘
```

---

## Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | React 18 | Search UI, filter panel, result cards |
| Backend | FastAPI + Uvicorn | REST API, query handling |
| Database | MongoDB Atlas M0 | Document storage + vector index |
| Vector Search | Atlas Vector Search | Cosine similarity over 384-dim embeddings |
| Embeddings | `all-MiniLM-L6-v2` | Local, free, no API key needed |


# BiblioSearch

BiblioSearch is a full-stack semantic book search application. It embeds natural-language queries with a local Sentence Transformers model, searches chunk embeddings in MongoDB Atlas Vector Search, and presents the best matching book with its metadata and source excerpt.

The repository includes a React interface, a FastAPI backend, a synthetic 1,000-book test corpus, ingestion tooling, and retrieval evaluation scripts.

## Features

- Semantic search with `all-MiniLM-L6-v2`
- MongoDB Atlas Vector Search with cosine similarity
- Exact, case-insensitive book-title lookup
- Genre, author, year, reading-level, and keyword filters
- Search results grouped by book, with the highest-ranked matching chunk shown
- Book details, keywords, descriptions, and "find similar books" support
- BM25 baseline and dense retrieval evaluation tooling

## Technology

| Area | Technology |
| --- | --- |
| Frontend | React 19, Vite 8, Tailwind CSS 4, Axios, Lucide React |
| Backend | Python, FastAPI, Uvicorn |
| Search | MongoDB Atlas Vector Search, Sentence Transformers |
| Embeddings | `sentence-transformers/all-MiniLM-L6-v2`, 384 dimensions |
| Baseline retrieval | rank-bm25 |
| Database | MongoDB / MongoDB Atlas |

## Repository Structure

```text
Bibilosearch-1/
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── BookCover.jsx
│   │   ├── BookDetailsModal.jsx
│   │   └── assets/
│   ├── package.json
│   └── vite.config.js
└── backend/
    ├── main.py                 # FastAPI application and API routes
    ├── search.py               # Dense retrieval and metadata filtering
    ├── bm25_search.py          # BM25 retrieval baseline
    ├── ingest.py               # Chunking, embedding, and MongoDB ingestion
    ├── requirements.txt
    ├── ingestion/
    │   ├── books/              # 1,000 corpus text files
    │   └── metadata.csv        # Book metadata
    └── evaluation/
        ├── queries.json
        ├── qrels.json
        ├── comparison_results.csv
        ├── comparison_summary.json
        └── retrieval_rankings.json
```

## Corpus

The included corpus contains:

- 1,000 synthetic book records and text files
- 20 genres
- 301 authors
- 3 reading levels: beginner, intermediate, and advanced
- Publication years from 1850 through 2026
- English-language text
- Metadata in `backend/ingestion/metadata.csv`

These are generated test documents rather than the complete Project Gutenberg collection claimed by some earlier documentation.

## Prerequisites

- Python 3.11 or later
- Node.js 18 or later
- npm
- A MongoDB Atlas cluster
- Internet access the first time Sentence Transformers downloads the embedding model

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/Khyathi1/Bibilosearch.git
cd Bibilosearch
```

### 2. Configure MongoDB

Create a MongoDB Atlas cluster, database user, and network access rule. Then create `backend/.env`:

```env
MONGODB_URI=mongodb+srv://<username>:<password>@<cluster-host>/<database>?retryWrites=true&w=majority
DB_NAME=bibliosearch
COLLECTION_NAME=books
EMBEDDING_MODEL=all-MiniLM-L6-v2
VECTOR_INDEX=book_vector_index
CHUNK_SIZE=500
CHUNK_OVERLAP=50
```

Do not commit `.env` or MongoDB credentials. The root `.gitignore` excludes environment and secret files.

### 3. Install backend dependencies

From the repository root:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

On macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 4. Ingest the corpus

Run the ingestion script from `backend/`:

```bash
python ingest.py
```

The script:

1. Verifies every text file has matching metadata.
2. Splits text into approximately 500-word chunks with 50-word overlap.
3. Generates 384-dimensional embeddings locally.
4. Inserts chunk documents into MongoDB.
5. Prompts for confirmation before dropping the existing collection.

Type `DELETE bibliosearch.books` when prompted to replace the collection.

### 5. Create the Atlas Vector Search index

In MongoDB Atlas, open **Atlas Search**, create a **Vector Search** index on database `bibliosearch` and collection `books`, and use this definition:

```json
{
  "fields": [
    {
      "type": "vector",
      "path": "embedding",
      "numDimensions": 384,
      "similarity": "cosine"
    },
    { "type": "filter", "path": "genre" },
    { "type": "filter", "path": "author" },
    { "type": "filter", "path": "year_published" },
    { "type": "filter", "path": "reading_level" },
    { "type": "filter", "path": "keywords" },
    { "type": "filter", "path": "book_title" }
  ]
}
```

Name the index `book_vector_index`, or change `VECTOR_INDEX` in `backend/.env` to match a different name. Wait until the index status is ready before starting searches.

### 6. Start the backend

```bash
cd backend
python -m uvicorn main:app --reload --port 8000
```

- API: <http://localhost:8000>
- Swagger UI: <http://localhost:8000/docs>
- ReDoc: <http://localhost:8000/redoc>

### 7. Start the frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the Vite URL printed in the terminal, normally <http://localhost:5173>.

## API

### `GET /`

Health check.

```json
{
  "message": "BiblioSearch API is running"
}
```

### `GET /filters`

Returns distinct genres, authors, reading levels, languages, keywords, and the publication-year range.

### `GET /genres`

Returns the available genres.

### `POST /search`

Runs an exact title lookup or semantic vector search.

```json
{
  "query": "artificial intelligence and futuristic societies",
  "title": null,
  "genres": ["Science Fiction"],
  "author": null,
  "year_min": 1900,
  "year_max": 2026,
  "reading_levels": ["advanced"],
  "keywords": ["artificial intelligence"],
  "top_k": 10
}
```

Set `title` instead of `query` for an exact, case-insensitive title lookup.

Example response:

```json
{
  "query": "artificial intelligence and futuristic societies",
  "title": null,
  "count": 10,
  "results": [
    {
      "book_id": "SYN0003",
      "book_title": "The Endless Compass of the Blue Coast (0003)",
      "author": "Cameron Chen",
      "genre": "Science Fiction",
      "year_published": 1885,
      "reading_level": "beginner",
      "language": "English",
      "description": "A synthetic science fiction work.",
      "keywords": ["future societies", "space travel"],
      "chunk_text": "Matching passage text...",
      "chunk_index": 4,
      "score": 0.82
    }
  ]
}
```

The title, query, and metadata fields are optional, but the request must include a non-empty query or title.

## How Search Works

1. A book is split into overlapping text chunks during ingestion.
2. Each chunk receives a 384-dimensional embedding.
3. The chunk document is stored with book metadata.
4. The user's query is embedded with the same model.
5. Atlas Vector Search retrieves the closest chunks using cosine similarity.
6. MongoDB metadata filters restrict results.
7. BiblioSearch keeps only the highest-ranked chunk for each book.

## Evaluation

The backend includes scripts for comparing BM25 with dense vector retrieval:

```bash
cd backend
python prepare_evaluation.py
python evaluation_runner.py
python make_judgment_pool.py
```

- `prepare_evaluation.py` creates fixed queries and metadata-derived relevance judgments.
- `evaluation_runner.py` measures Recall@5, MRR@10, nDCG@10, and median latency.
- `make_judgment_pool.py` combines BM25 and dense rankings for manual review.

The existing comparison summary reports a sample run of:

| System | Recall@5 | MRR@10 | nDCG@10 | Median latency |
| --- | ---: | ---: | ---: | ---: |
| BM25 | 0.07 | 1.0 | 0.9931 | 1.31 ms |
| Dense | 0.07 | 1.0 | 0.9864 | 65.65 ms |

These values are evaluation artifacts and may change with the corpus, index, hardware, or MongoDB configuration.

## Useful Commands

```bash
# Frontend development server
cd frontend && npm run dev

# Frontend production build
cd frontend && npm run build

# Frontend lint
cd frontend && npm run lint

# Backend API
cd backend && python -m uvicorn main:app --reload --port 8000

# Ingest and replace the MongoDB collection
cd backend && python ingest.py

# Corpus inspection
cd backend && python inspect_corpus.py

# BM25 smoke test
cd backend && python bm25_search.py
```

## Troubleshooting

- **`MONGODB_URI is missing from backend/.env`**: verify the environment file location and variable name.
- **MongoDB connection timeout**: confirm the Atlas network access rule and database credentials.
- **Vector search fails**: verify the index name, `embedding` vector field, 384 dimensions, cosine similarity, filter fields, and READY status.
- **Frontend cannot connect**: ensure FastAPI is running on port 8000 and check the browser console for CORS or network errors.
- **No filter values are returned**: confirm that ingestion completed and `DB_NAME` / `COLLECTION_NAME` match the database and collection used by the frontend.
- **Model download is slow**: Sentence Transformers downloads `all-MiniLM-L6-v2` during the first use.

