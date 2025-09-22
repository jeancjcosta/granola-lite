import React, { useEffect, useMemo, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { createNote, updateNote, listNotes } from "../api/client";
import type { CreateNote, Note } from "../api/types";

type Props = {
  selectedId: string | null;
};

export default function NoteForm({ selectedId }: Props) {
  const qc = useQueryClient();
  const notesQ = useQuery({ queryKey: ["notes"], queryFn: listNotes });
  const selected = useMemo<Note | undefined>(
    () => (notesQ.data ?? []).find((n) => n.id === selectedId || ""),
    [notesQ.data, selectedId]
  );

  const [title, setTitle] = useState(selected?.title ?? "");
  const [content, setContent] = useState(selected?.content ?? "");
  const [tags, setTags] = useState<string>((selected?.tags ?? []).join(", "));

  useEffect(() => {
    setTitle(selected?.title ?? "");
    setContent(selected?.content ?? "");
    setTags((selected?.tags ?? []).join(", "));
  }, [selectedId, selected?.title, selected?.content, selected?.tags]);

  const create = useMutation({
    mutationFn: (payload: CreateNote) => createNote(payload),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["notes"] });
    }
  });

  const update = useMutation({
    mutationFn: (payload: CreateNote) =>
      updateNote(selected!.id, payload),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["notes"] });
    }
  });

  const onSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const payload: CreateNote = {
      title: title.trim(),
      content: content.trim(),
      tags: tags
        .split(",")
        .map((t) => t.trim())
        .filter(Boolean)
    };
    if (selected) {
      update.mutate(payload);
    } else {
      create.mutate(payload);
      setTitle("");
      setContent("");
      setTags("");
    }
  };

  return (
    <section className="panel" aria-label="Note form">
      <h2>{selected ? "Edit note" : "New note"}</h2>
      <form className="stack" onSubmit={onSubmit}>
        <div>
          <label htmlFor="title">Title</label>
          <input
            id="title"
            name="title"
            type="text"
            required
            minLength={1}
            maxLength={200}
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            aria-describedby="title-help"
          />
          <small id="title-help" className="muted">
            1–200 characters
          </small>
        </div>
        <div>
          <label htmlFor="content">Content</label>
          <textarea
            id="content"
            name="content"
            rows={10}
            required
            value={content}
            onChange={(e) => setContent(e.target.value)}
          />
        </div>
        <div>
          <label htmlFor="tags">Tags (comma-separated)</label>
          <input
            id="tags"
            name="tags"
            type="text"
            value={tags}
            onChange={(e) => setTags(e.target.value)}
          />
        </div>
        <div className="row" style={{ justifyContent: "flex-end" }}>
          <button
            type="submit"
            aria-disabled={create.isPending || update.isPending}
          >
            {selected ? (update.isPending ? "Saving…" : "Save") : create.isPending ? "Creating…" : "Create"}
          </button>
        </div>
        {(create.isError || update.isError) && (
          <p role="alert" className="muted">
            {(create.error as any)?.message || (update.error as any)?.message}
          </p>
        )}
      </form>
    </section>
  );
}