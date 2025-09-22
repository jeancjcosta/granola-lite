import React, { useState } from "react";

type Props = {
  onSubmit: (title: string, content: string) => void;
};

export default function UploadForm({ onSubmit }: Props) {
  const [title, setTitle] = useState("");
  const [text, setText] = useState("");

  return (
    <form
      className="panel stack"
      onSubmit={(e) => {
        e.preventDefault();
        onSubmit(title.trim(), text.trim());
      }}
      aria-label="Ingestion form"
    >
      <h3>Quick ingest (text/markdown)</h3>
      <label htmlFor="uf-title">Title</label>
      <input
        id="uf-title"
        value={title}
        onChange={(e) => setTitle(e.target.value)}
        required
      />
      <label htmlFor="uf-content">Content</label>
      <textarea
        id="uf-content"
        rows={6}
        value={text}
        onChange={(e) => setText(e.target.value)}
        required
      />
      <div className="row" style={{ justifyContent: "flex-end" }}>
        <button type="submit">Ingest</button>
      </div>
    </form>
  );
}