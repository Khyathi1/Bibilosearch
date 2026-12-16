BiblioSearch Synthetic 1,000-Book Corpus

Contains 1,000 original SHORT synthetic book-like text documents, not full-length published books.
Files:
- books/: 1,000 UTF-8 text files
- metadata.csv: metadata for every text file
- ingest.py: metadata-driven ingestion script; no hardcoded per-book dictionary

Extract books/, metadata.csv, and ingest.py into your backend folder so that:
backend/ingest.py
backend/metadata.csv
backend/books/*.txt

Install: pip install pymongo python-dotenv sentence-transformers
Set MONGODB_URI and DB_NAME=bibliosearch in .env
Run: python -u backend/ingest.py
Confirm by typing: DELETE bibliosearch.books

Dropping the collection removes its Atlas Vector Search index. Recreate it after ingestion:
embedding vector, 384 dimensions, cosine; filters: genre, reading_level, language, year_published, author.
All author names, titles, years, and content are synthetic test data.
