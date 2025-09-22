import React, { useState } from "react";

type Props = {
  onSearch: (query: string) => void;
  disabled?: boolean;
};

export default function SearchBox({ onSearch, disabled }: Props) {
  const [q, setQ] = useState("");

  return (
    <form
      className="row"
      onSubmit={(e) => {
        e.preventDefault();
        onSearch(q.trim());
      }}
      aria-label="Search form"
    >
      <label htmlFor="search" className="visually-hidden">
        Search
      </label>
      <input
        id="search"
        type="text"
        placeholder="Ask a question about your notes…"
        value={q}
        onChange={(e) => setQ(e.target.value)}
        aria-label="Ask a question"
      />
      <button type="submit" disabled={disabled || q.trim().length < 2}>
        Ask
      </button>
    </form>
  );
}