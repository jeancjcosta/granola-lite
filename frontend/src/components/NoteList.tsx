import React from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { deleteNote, listNotes } from "../api/client";
import type { Note } from "../api/types";

type Props = {
  selectedId?: string | null;
  onSelect: (id: string | null) => void;
};

export default function NoteList({ selectedId, onSelect }: Props) {
  const qc = useQueryClient();
  const notesQ = useQuery({
    queryKey: ["notes"],
    queryFn: listNotes
  });

  const del = useMutation({
    mutationFn: (id: string) => deleteNote(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["notes"] })
  });

  return (
    <section className="panel" aria-label="Notes list">
      <div className="row" style={{ justifyContent: "space-between" }}>
        <h2>Notes</h2>
        <button
          className="button-secondary"
          onClick={() => onSelect(null)}
          aria-label="Create new note"
        >
          + New
        </button>
      </div>
      {notesQ.isLoading && <p className="muted">Loading notes…</p>}
      {notesQ.isError && (
        <p role="alert">Failed to load notes. {(notesQ.error as any)?.message}</p>
      )}
      <ul role="list" aria-busy={notesQ.isLoading}>
        {(notesQ.data ?? []).map((n: Note) => (
          <li
            key={n.id}
            className="row"
            style={{
              justifyContent: "space-between",
              padding: "6px 0",
              borderBottom: "1px solid var(--border)"
            }}
          >
            <button
              className="button-secondary"
              onClick={() => onSelect(n.id)}
              aria-pressed={selectedId === n.id}
              aria-label={`Open note ${n.title}`}
            >
              {n.title || "(untitled)"}
            </button>
            <div className="row">
              <small className="muted">
                {new Date(n.updated_at).toLocaleString()}
              </small>
              <button
                onClick={() => del.mutate(n.id)}
                aria-label={`Delete note ${n.title}`}
                className="button-secondary"
                style={{ borderColor: "var(--danger)", color: "var(--danger)" }}
                disabled={del.isPending}
              >
                Delete
              </button>
            </div>
          </li>
        ))}
      </ul>
    </section>
  );
}
