
import { useState, useEffect } from "react";
import axios from "axios";
import {
  Search,
  BookOpen,
  SlidersHorizontal,
  Sparkles,
  Library,
  Clock3,
  UserRound,
  ArrowRight,
  LoaderCircle,
} from "lucide-react";

import BookCover from "./BookCover";
import BookDetailsModal from "./BookDetailsModal";

const API = "http://127.0.0.1:8000";

export default function App() {
  const [query, setQuery] = useState("");

  const [filters, setFilters] = useState({
    genres: [],
    authors: [],
    reading_levels: [],
    keywords: [],
    year_range: { min: 1850, max: 2026 },
  });

  const [selectedGenre, setSelectedGenre] = useState("");
  const [selectedAuthor, setSelectedAuthor] = useState("");
  const [selectedLevel, setSelectedLevel] = useState("");
  const [selectedKeyword, setSelectedKeyword] = useState("");

  const [yearMin, setYearMin] = useState(1850);
  const [yearMax, setYearMax] = useState(2026);

  const [results, setResults] = useState([]);
  const [selectedBook, setSelectedBook] = useState(null);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [hasSearched, setHasSearched] = useState(false);

  // Load filter values from FastAPI
  useEffect(() => {
    axios
      .get(`${API}/filters`)
      .then((response) => {
        const data = response.data;

        setFilters(data);
        setYearMin(data.year_range.min);
        setYearMax(data.year_range.max);
      })
      .catch(() => {
        setError(
          "Cannot connect to the backend. Start your FastAPI server."
        );
      });
  }, []);

  // Clear all filters
  const clearFilters = () => {
    setSelectedGenre("");
    setSelectedAuthor("");
    setSelectedLevel("");
    setSelectedKeyword("");

    setYearMin(filters.year_range.min);
    setYearMax(filters.year_range.max);
  };

  // Shared search function
  const executeSearch = async (searchQuery, useFilters = true) => {
    if (!searchQuery.trim()) {
      setError("Please enter a search query.");
      return;
    }

    setLoading(true);
    setError("");
    setHasSearched(true);

    try {
      const response = await axios.post(`${API}/search`, {
        query: searchQuery.trim(),

        genres:
          useFilters && selectedGenre
            ? [selectedGenre]
            : [],

        author:
          useFilters && selectedAuthor
            ? selectedAuthor
            : null,

        reading_levels:
          useFilters && selectedLevel
            ? [selectedLevel]
            : [],

        keywords:
          useFilters && selectedKeyword
            ? [selectedKeyword]
            : [],

        year_min: useFilters
          ? yearMin
          : filters.year_range.min,

        year_max: useFilters
          ? yearMax
          : filters.year_range.max,

        top_k: 10,
      });

      setResults(response.data.results || []);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Search failed. Please try again."
      );

      setResults([]);
    } finally {
      setLoading(false);
    }
  };

  // Normal semantic search
  const handleSearch = (event) => {
    event?.preventDefault();
    executeSearch(query, true);
  };

  // Find books with similar themes
  const handleFindSimilar = (book) => {
    const similarQuery = [
      book.genre,
      ...(book.keywords || []),
      book.description || "",
    ].join(" ");

    setSelectedBook(null);
    setQuery(similarQuery);

    clearFilters();

    executeSearch(similarQuery, false);
  };

  // Handle clicking on a book card
  const handleBookClick = (book) => {
    setSelectedBook(book);
  };

  // Handle keyboard interaction with book cards
  const handleCardKeyDown = (event, book) => {
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      handleBookClick(book);
    }
  };

  return (
    <div className="min-h-screen bg-[#f8f7f3] text-[#252b25]">

      {/* Navigation */}
      <nav className="flex items-center justify-between border-b border-[#e9e6dd] bg-white px-6 py-5 md:px-12">

        <div className="flex items-center gap-3">
          <div className="rounded-xl bg-[#263e32] p-2.5 text-white">
            <BookOpen size={23} />
          </div>

          <div>
            <h1 className="text-xl font-bold tracking-tight">
              BiblioSearch
            </h1>

            <p className="text-xs text-gray-500">
              Discover beyond keywords
            </p>
          </div>
        </div>

        <div className="hidden items-center gap-8 text-sm font-medium text-gray-600 md:flex">
          <span className="text-[#263e32]">Discover</span>
          <span>Explore Library</span>
          <span>About</span>
        </div>

        <div className="rounded-full bg-[#edf1eb] px-4 py-2 text-xs font-semibold text-[#385c43]">
          AI-powered discovery
        </div>
      </nav>

      {/* Hero */}
      <section className="mx-auto max-w-7xl px-6 pb-12 pt-16 md:px-12 md:pt-24">

        <div className="mx-auto max-w-3xl text-center">

          <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-[#dce5d9] bg-white px-4 py-2 text-xs font-semibold text-[#46634c]">
            <Sparkles size={15} />
            SEMANTIC BOOK DISCOVERY
          </div>

          <h2 className="text-4xl font-semibold leading-tight tracking-tight md:text-6xl">
            Find your next

            <span className="block font-serif italic text-[#557b5d]">
              meaningful read.
            </span>
          </h2>

          <p className="mx-auto mt-6 max-w-xl text-base leading-7 text-gray-500">
            Search by ideas, themes, and meaning. Describe the
            story you're looking for, and let AI find books
            that match.
          </p>

          {/* Search bar */}
          <form onSubmit={handleSearch} className="mt-10">

            <div className="flex items-center rounded-2xl border border-[#e5e2d9] bg-white p-2 shadow-lg shadow-[#263e32]/5">

              <Search
                className="ml-3 shrink-0 text-gray-400"
                size={22}
              />

              <input
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Describe the book you're looking for..."
                className="min-w-0 flex-1 bg-transparent px-4 py-4 text-sm outline-none"
              />

              <button
                type="submit"
                disabled={loading}
                className="flex items-center gap-2 rounded-xl bg-[#263e32] px-5 py-4 text-sm font-semibold text-white transition hover:bg-[#385c43] disabled:opacity-60"
              >
                {loading ? (
                  <LoaderCircle
                    className="animate-spin"
                    size={17}
                  />
                ) : (
                  <Search size={17} />
                )}

                <span className="hidden sm:inline">
                  Search
                </span>
              </button>
            </div>
          </form>

          <p className="mt-4 text-xs text-gray-400">
            Try: "A mystery involving hidden evidence and ancient secrets"
          </p>
        </div>
      </section>

      {/* Main content */}
      <main className="mx-auto grid max-w-7xl grid-cols-1 gap-8 px-6 pb-20 md:grid-cols-[260px_1fr] md:px-12">

        {/* Filter sidebar */}
        <aside className="h-fit rounded-2xl border border-[#e9e6dd] bg-white p-6">

          <div className="mb-7 flex items-center justify-between">

            <div className="flex items-center gap-2 font-semibold">
              <SlidersHorizontal size={18} />
              Refine Search
            </div>

            <button
              onClick={clearFilters}
              className="text-xs font-medium text-[#557b5d] hover:underline"
            >
              Clear all
            </button>
          </div>

          <div className="space-y-6">

            {/* Genre */}
            <div>
              <label className="mb-2 block text-sm font-semibold">
                Genre
              </label>

              <select
                value={selectedGenre}
                onChange={(e) => setSelectedGenre(e.target.value)}
                className="w-full rounded-xl border border-gray-200 bg-[#fafaf8] p-3 text-sm outline-none"
              >
                <option value="">All genres</option>

                {filters.genres?.map((genre) => (
                  <option key={genre} value={genre}>
                    {genre}
                  </option>
                ))}
              </select>
            </div>

            {/* Author */}
            <div>
              <label className="mb-2 block text-sm font-semibold">
                Author
              </label>

              <select
                value={selectedAuthor}
                onChange={(e) => setSelectedAuthor(e.target.value)}
                className="w-full rounded-xl border border-gray-200 bg-[#fafaf8] p-3 text-sm outline-none"
              >
                <option value="">All authors</option>

                {filters.authors?.map((author) => (
                  <option key={author} value={author}>
                    {author}
                  </option>
                ))}
              </select>
            </div>

            {/* Reading level */}
            <div>
              <label className="mb-2 block text-sm font-semibold">
                Reading level
              </label>

              <select
                value={selectedLevel}
                onChange={(e) => setSelectedLevel(e.target.value)}
                className="w-full rounded-xl border border-gray-200 bg-[#fafaf8] p-3 text-sm outline-none"
              >
                <option value="">All levels</option>

                {filters.reading_levels?.map((level) => (
                  <option key={level} value={level}>
                    {level}
                  </option>
                ))}
              </select>
            </div>

            {/* Keyword */}
            <div>
              <label className="mb-2 block text-sm font-semibold">
                Keyword
              </label>

              <select
                value={selectedKeyword}
                onChange={(e) => setSelectedKeyword(e.target.value)}
                className="w-full rounded-xl border border-gray-200 bg-[#fafaf8] p-3 text-sm outline-none"
              >
                <option value="">All keywords</option>

                {filters.keywords?.map((keyword) => (
                  <option key={keyword} value={keyword}>
                    {keyword}
                  </option>
                ))}
              </select>
            </div>

            {/* Publication year */}
            <div>
              <label className="mb-3 block text-sm font-semibold">
                Publication year
              </label>

              <div className="flex items-center gap-2">

                <input
                  type="number"
                  value={yearMin}
                  min={filters.year_range?.min}
                  max={yearMax}
                  onChange={(e) =>
                    setYearMin(Number(e.target.value))
                  }
                  className="w-1/2 rounded-lg border border-gray-200 p-2 text-sm"
                />

                <span className="text-gray-400">–</span>

                <input
                  type="number"
                  value={yearMax}
                  min={yearMin}
                  max={filters.year_range?.max}
                  onChange={(e) =>
                    setYearMax(Number(e.target.value))
                  }
                  className="w-1/2 rounded-lg border border-gray-200 p-2 text-sm"
                />
              </div>
            </div>

          </div>

          <button
            onClick={handleSearch}
            disabled={loading}
            className="mt-8 flex w-full items-center justify-center gap-2 rounded-xl bg-[#263e32] py-3 text-sm font-semibold text-white hover:bg-[#385c43] disabled:opacity-60"
          >
            Apply filters
            <ArrowRight size={16} />
          </button>
        </aside>

        {/* Results */}
        <section>

          <div className="mb-6 flex flex-wrap items-center justify-between gap-3">

            <div>
              <p className="text-xs font-semibold uppercase tracking-widest text-[#79917b]">
                YOUR DISCOVERY SPACE
              </p>

              <h3 className="mt-2 text-2xl font-semibold">
                {hasSearched
                  ? "Search results"
                  : "Explore the library"}
              </h3>
            </div>

            <div className="flex items-center gap-2 text-sm text-gray-500">
              <Library size={17} />

              {hasSearched
                ? `${results.length} books found`
                : "1,000 books"}
            </div>
          </div>

          {/* Error */}
          {error && (
            <div className="mb-5 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
              {error}
            </div>
          )}

          {/* Loading */}
          {loading && (
            <div className="flex items-center justify-center gap-3 rounded-2xl border border-gray-200 bg-white p-12 text-gray-500">
              <LoaderCircle className="animate-spin" />
              Finding books that match your ideas...
            </div>
          )}

          {/* Initial state */}
          {!loading && !hasSearched && (
            <div className="rounded-2xl border border-dashed border-[#d9ded4] bg-white/70 px-6 py-20 text-center">

              <div className="mx-auto mb-5 flex h-16 w-16 items-center justify-center rounded-2xl bg-[#edf1eb] text-[#557b5d]">
                <BookOpen size={30} />
              </div>

              <h4 className="text-lg font-semibold">
                Your next discovery awaits
              </h4>

              <p className="mx-auto mt-2 max-w-md text-sm leading-6 text-gray-500">
                Search for a story, an idea, or a topic.
                Your matching books will appear here.
              </p>
            </div>
          )}

          {/* No results */}
          {!loading &&
            hasSearched &&
            results.length === 0 &&
            !error && (
              <div className="rounded-2xl bg-white p-12 text-center text-gray-500">
                No matching books found. Try another query
                or change your filters.
              </div>
            )}

          {/* Book cards */}
          {!loading && results.length > 0 && (

            <div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-2">

              {results.map((book) => (

                <article
                  key={book.book_id}
                  role="button"
                  tabIndex={0}
                  aria-label={`View details for ${book.book_title}`}
                  onClick={() => handleBookClick(book)}
                  onKeyDown={(event) =>
                    handleCardKeyDown(event, book)
                  }
                  className="group cursor-pointer rounded-2xl border border-[#e9e6dd] bg-white p-5 transition duration-300 hover:-translate-y-1 hover:shadow-xl hover:shadow-[#263e32]/10 focus:outline-none focus:ring-2 focus:ring-[#557b5d]"
                >

                  {/* Dynamic book cover */}
                  <div className="mb-5">
                    <BookCover book={book} />
                  </div>

                  {/* Genre and score */}
                  <div className="mb-3 flex items-center justify-between gap-2">

                    <span className="rounded-full bg-[#edf1eb] px-3 py-1 text-xs font-semibold text-[#46634c]">
                      {book.genre}
                    </span>

                    <span className="text-xs text-gray-400">
                      Match score:{" "}
                      {Number(book.score).toFixed(3)}
                    </span>
                  </div>

                  {/* Title */}
                  <h4 className="text-lg font-semibold leading-snug transition group-hover:text-[#557b5d]">
                    {book.book_title}
                  </h4>

                  {/* Metadata */}
                  <div className="mt-3 flex flex-wrap gap-3 text-xs text-gray-500">

                    <span className="flex items-center gap-1">
                      <UserRound size={13} />
                      {book.author}
                    </span>

                    <span className="flex items-center gap-1">
                      <Clock3 size={13} />
                      {book.year_published}
                    </span>
                  </div>

                  {/* Description */}
                  <p className="mt-4 line-clamp-3 text-sm leading-6 text-gray-500">
                    {book.description}
                  </p>

                  {/* Keywords */}
                  <div className="mt-4 flex flex-wrap gap-2">

                    {book.keywords?.slice(0, 3).map((keyword) => (
                      <span
                        key={keyword}
                        className="rounded-md bg-[#f6f5f0] px-2 py-1 text-xs text-gray-500"
                      >
                        {keyword}
                      </span>
                    ))}

                  </div>

                  <div className="mt-5 flex items-center justify-between border-t border-[#f0eee8] pt-4 text-xs font-semibold text-[#557b5d]">
                    <span>View book details</span>
                    <ArrowRight size={15} />
                  </div>

                </article>
              ))}

            </div>
          )}

        </section>
      </main>

      {/* Footer */}
      <footer className="border-t border-[#e9e6dd] bg-white px-6 py-7 text-center text-xs text-gray-400">
        BiblioSearch · Discover books through meaning, not just words.
      </footer>

      {/* Book details modal */}
      <BookDetailsModal
        book={selectedBook}
        onClose={() => setSelectedBook(null)}
        onFindSimilar={handleFindSimilar}
      />

    </div>
  );
}
