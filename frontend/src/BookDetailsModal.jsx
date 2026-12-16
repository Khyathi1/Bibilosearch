
import { X, BookOpen, UserRound, Calendar, Sparkles } from "lucide-react";
import BookCover from "./BookCover";

export default function BookDetailsModal({ book, onClose, onFindSimilar }) {
  if (!book) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4 backdrop-blur-sm"
      onClick={onClose}
    >
      <div
        role="dialog"
        aria-modal="true"
        aria-labelledby="book-title"
        className="relative max-h-[90vh] w-full max-w-2xl overflow-y-auto rounded-3xl bg-[#f8f7f3] p-6 shadow-2xl md:p-9"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Close button */}
        <button
          onClick={onClose}
          aria-label="Close book details"
          className="absolute right-5 top-5 z-10 rounded-full bg-white p-2 text-gray-600 shadow-sm transition hover:bg-gray-100"
        >
          <X size={20} />
        </button>

        {/* Book cover */}
        <div className="mb-7">
          <BookCover book={book} />
        </div>

        {/* Genre and score */}
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
          <span className="rounded-full bg-[#e7eee5] px-4 py-2 text-xs font-semibold text-[#46634c]">
            {book.genre}
          </span>

          <span className="text-sm text-gray-500">
            Similarity score: {Number(book.score).toFixed(3)}
          </span>
        </div>

        {/* Title */}
        <h2
          id="book-title"
          className="font-serif text-3xl font-bold leading-tight text-[#263e32]"
        >
          {book.book_title}
        </h2>

        <p className="mt-2 text-sm text-gray-500">
          Book ID: {book.book_id}
        </p>

        {/* Metadata */}
        <div className="my-6 grid grid-cols-1 gap-3 sm:grid-cols-3">
          <div className="rounded-xl bg-white p-4">
            <UserRound className="mb-2 text-[#557b5d]" size={20} />
            <p className="text-xs text-gray-400">Author</p>
            <p className="mt-1 text-sm font-semibold">{book.author}</p>
          </div>

          <div className="rounded-xl bg-white p-4">
            <Calendar className="mb-2 text-[#557b5d]" size={20} />
            <p className="text-xs text-gray-400">Published</p>
            <p className="mt-1 text-sm font-semibold">
              {book.year_published}
            </p>
          </div>

          <div className="rounded-xl bg-white p-4">
            <BookOpen className="mb-2 text-[#557b5d]" size={20} />
            <p className="text-xs text-gray-400">Reading level</p>
            <p className="mt-1 text-sm font-semibold capitalize">
              {book.reading_level}
            </p>
          </div>
        </div>

        {/* Description */}
        <section className="mb-6">
          <h3 className="mb-3 text-lg font-semibold text-[#263e32]">
            About this book
          </h3>

          <p className="text-sm leading-7 text-gray-600">
            {book.description || "No description available."}
          </p>
        </section>

        {/* Keywords */}
        <section className="mb-8">
          <h3 className="mb-3 text-lg font-semibold text-[#263e32]">
            Topics and keywords
          </h3>

          <div className="flex flex-wrap gap-2">
            {book.keywords?.map((keyword) => (
              <span
                key={keyword}
                className="rounded-lg bg-white px-3 py-2 text-xs text-gray-600"
              >
                {keyword}
              </span>
            ))}
          </div>
        </section>

        {/* Similar books action */}
        <button
          onClick={() => onFindSimilar(book)}
          className="flex w-full items-center justify-center gap-2 rounded-xl bg-[#263e32] px-5 py-4 text-sm font-semibold text-white transition hover:bg-[#385c43]"
        >
          <Sparkles size={18} />
          Find similar books
        </button>
      </div>
    </div>
  );
}
