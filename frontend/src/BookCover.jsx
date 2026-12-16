
import React from "react";

const themes = {
  "Science Fiction": {
    background: "linear-gradient(145deg, #172554, #4338ca, #818cf8)",
    accent: "#c7d2fe",
    label: "FUTURE WORLDS",
  },
  Fantasy: {
    background: "linear-gradient(145deg, #422006, #92400e, #d97706)",
    accent: "#fde68a",
    label: "MAGICAL REALMS",
  },
  Mystery: {
    background: "linear-gradient(145deg, #111827, #374151, #64748b)",
    accent: "#cbd5e1",
    label: "SECRETS & CLUES",
  },
  Adventure: {
    background: "linear-gradient(145deg, #14532d, #15803d, #86a44b)",
    accent: "#dcfce7",
    label: "BEYOND THE MAP",
  },
  Romance: {
    background: "linear-gradient(145deg, #881337, #be185d, #f472b6)",
    accent: "#fce7f3",
    label: "MATTERS OF HEART",
  },
  Historical: {
    background: "linear-gradient(145deg, #78350f, #a16207, #d6a75d)",
    accent: "#fef3c7",
    label: "TALES OF HISTORY",
  },
  Horror: {
    background: "linear-gradient(145deg, #18181b, #450a0a, #991b1b)",
    accent: "#fecaca",
    label: "DARK STORIES",
  },
};

const fallback = {
  background: "linear-gradient(145deg, #263e32, #557b5d, #a3b18a)",
  accent: "#f0fdf4",
  label: "DISCOVER SOMETHING NEW",
};

export default function BookCover({ book }) {
  const theme = themes[book.genre] || fallback;

  return (
    <div
      className="group relative flex h-52 w-full flex-col justify-between overflow-hidden rounded-xl p-5 text-white shadow-inner transition duration-300 group-hover:scale-[1.01]"
      style={{ background: theme.background }}
    >
      <div
        className="absolute -right-8 -top-10 h-40 w-40 rounded-full border opacity-20"
        style={{ borderColor: theme.accent, borderWidth: 2 }}
      />

      <div
        className="absolute -bottom-12 -left-8 h-36 w-36 rounded-full border opacity-20"
        style={{ borderColor: theme.accent, borderWidth: 2 }}
      />

      <div className="relative z-10 flex items-center justify-between">
        <span
          className="text-[9px] font-bold tracking-[0.25em]"
          style={{ color: theme.accent }}
        >
          BIBLIOSEARCH
        </span>
        <span className="text-xs opacity-80">✦</span>
      </div>

      <div className="relative z-10">
        <div
          className="mb-3 text-[9px] font-semibold tracking-[0.2em]"
          style={{ color: theme.accent }}
        >
          {theme.label}
        </div>

        <h3 className="max-w-[90%] font-serif text-xl font-bold leading-tight">
          {book.book_title}
        </h3>

        <div
          className="mt-3 h-px w-12"
          style={{ backgroundColor: theme.accent }}
        />

        <p className="mt-2 text-xs opacity-90">
          {book.author}
        </p>
      </div>
    </div>
  );
}
