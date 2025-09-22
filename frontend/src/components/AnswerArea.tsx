import React from "react";
import type { SearchResponse } from "../api/types";

type Props = {
  loading: boolean;
  error?: string;
  data?: SearchResponse;
};

export default function AnswerArea({ loading, error, data }: Props) {
  return (
    <section className="panel" aria-live="polite" aria-busy={loading}>
      <h2>AI answer</h2>
      {loading && <p className="muted">Thinking…</p>}
      {error && (
        <p role="alert" className="muted">
          {error}
        </p>
      )}
      {!loading && !error && data?.answer && (
        <div className="stack">
          <div>
            <p style={{ whiteSpace: "pre-wrap" }}>{data.answer}</p>
          </div>
          {data.citations?.length > 0 && (
            <div>
              <h3>Citations</h3>
              <ul>
                {data.citations.map((c, idx) => (
                  <li key={idx}>
                    [{c.title}] — chunk #{c.chunk_index} — {c.source}
                  </li>
                ))}
              </ul>
            </div>
          )}
          <details>
            <summary>Diagnostics</summary>
            <p className="muted">
              top_k={data.retrieval?.top_k}, scores={JSON.stringify(data.retrieval?.scores)}, tokens_used={data.retrieval?.tokens_used}
            </p>
          </details>
        </div>
      )}
      {!loading && !error && !data?.answer && (
        <p className="muted">Ask something to see an answer with citations.</p>
      )}
    </section>
  );
}
