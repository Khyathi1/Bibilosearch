
import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from search import collection, search_books, search_by_title


# Load environment variables
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))


# Initialize FastAPI
app = FastAPI(
    title="BiblioSearch API",
    description="Semantic book search with metadata filters",
    version="1.0.0"
)


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Search request model
class SearchRequest(BaseModel):
    query: str = ""
    title: str | None = None

    genres: list[str] = Field(default_factory=list)
    author: str | None = None

    year_min: int | None = None
    year_max: int | None = None

    reading_levels: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)

    top_k: int = 10


# Health check
@app.get("/")
def home():
    return {
        "message": "BiblioSearch API is running"
    }


# Retrieve available filter values
@app.get("/filters")
def get_filters():
    try:
        genres = sorted(
            value for value in collection.distinct("genre")
            if isinstance(value, str) and value.strip()
        )

        authors = sorted(
            value for value in collection.distinct("author")
            if isinstance(value, str) and value.strip()
        )

        reading_levels = sorted(
            value for value in collection.distinct("reading_level")
            if isinstance(value, str) and value.strip()
        )

        languages = sorted(
            value for value in collection.distinct("language")
            if isinstance(value, str) and value.strip()
        )

        # Collect unique keywords from keyword arrays
        keywords = sorted({
            keyword
            for document in collection.find(
                {},
                {"keywords": 1, "_id": 0}
            )
            for keyword in (document.get("keywords") or [])
            if isinstance(keyword, str) and keyword.strip()
        })

        # Retrieve publication year range
        oldest = collection.find_one(
            {"year_published": {"$exists": True}},
            sort=[("year_published", 1)],
            projection={"year_published": 1, "_id": 0}
        )

        newest = collection.find_one(
            {"year_published": {"$exists": True}},
            sort=[("year_published", -1)],
            projection={"year_published": 1, "_id": 0}
        )

        year_range = {
            "min": oldest.get("year_published") if oldest else None,
            "max": newest.get("year_published") if newest else None
        }

        return {
            "genres": genres,
            "authors": authors,
            "reading_levels": reading_levels,
            "languages": languages,
            "keywords": keywords,
            "year_range": year_range
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Could not retrieve filters: {str(e)}"
        )


# Retrieve genres separately
@app.get("/genres")
def get_genres():
    try:
        genres = sorted(
            value for value in collection.distinct("genre")
            if isinstance(value, str) and value.strip()
        )
        return {"genres": genres}

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Could not retrieve genres: {str(e)}"
        )


# Search books
@app.post("/search")
def search(request: SearchRequest):

    # Validate year range
    if (
        request.year_min is not None
        and request.year_max is not None
        and request.year_min > request.year_max
    ):
        raise HTTPException(
            status_code=400,
            detail="year_min cannot be greater than year_max"
        )

    # Validate result count
    if request.top_k < 1 or request.top_k > 100:
        raise HTTPException(
            status_code=400,
            detail="top_k must be between 1 and 100"
        )

    try:
        filters = {
            "genres": request.genres,
            "author": request.author,
            "year_min": request.year_min,
            "year_max": request.year_max,
            "reading_levels": request.reading_levels,
            "keywords": request.keywords
        }

        # Exact title search takes priority when title is provided
        if request.title and request.title.strip():
            results = search_by_title(
                title=request.title.strip(),
                filters=filters,
                top_k=request.top_k
            )

        # Otherwise, perform semantic search
        elif request.query and request.query.strip():
            results = search_books(
                query=request.query.strip(),
                filters=filters,
                top_k=request.top_k
            )

        else:
            raise HTTPException(
                status_code=400,
                detail="Please provide a search query or book title."
            )

        return {
            "query": request.query,
            "title": request.title,
            "count": len(results),
            "results": results
        }

    except HTTPException:
        raise

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(e)}"
        )
