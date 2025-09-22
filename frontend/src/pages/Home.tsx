import React, { useMemo, useState } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";
import NoteList from "../components/NoteList";
import NoteForm from "../components/NoteForm";
import RecordButton from "../components/RecordButton";
import SearchBox from "../components/SearchBox";
import AnswerArea from "../components/AnswerArea";
import { askAI, listNotes } from "../api/client";
import type { SearchRequest, SearchResponse } from "../api/types";

export default function Home() {
  const [selectedId, setSelectedId] = useState<string | null>(null);

  const notesQ = useQuery({
    queryKey: ["notes"],
    queryFn: listNotes
  });

  const corpusHash = useMemo(
    () =>
      (notesQ.data ?? [])
        .map((n: any) => `${n.id}:${n.updated_at}`)
        .join("|"),
    [notesQ.data]
  );

  const ai = useMutation<SearchResponse, Error, SearchRequest>({
    mutationFn: (body) => askAI(body)
  });

  function sendQuestion(question?: string, audio?: Blob) {
    const payload: SearchRequest = {
      question: question?.trim() || undefined,
      top_k: 5
    };
    if (audio) payload.audio = audio;
    ai.mutate(payload);
  }

  function onSearch(q: string) {
    sendQuestion(q);
  }

  function onAudio(audio: Blob) {
    sendQuestion(undefined, audio);
  }

  return (
    <>
      <section
        className="panel"
        aria-label="Search and actions"
        style={{ gridColumn: "1 / span 2" }}
      >
        <div className="row" style={{ justifyContent: "space-between" }}>
          <SearchBox onSearch={onSearch} disabled={ai.isPending} />
          <RecordButton onAudioRecorded={onAudio} disabled={ai.isPending} />
        </div>
      </section>

      <div className="panel" style={{ display: "none" }} aria-hidden="true">
        {corpusHash && null}
      </div>

      <NoteList
        selectedId={selectedId ?? undefined}
        onSelect={setSelectedId}
      />

      <div className="stack">
        <NoteForm selectedId={selectedId} />
        <AnswerArea
            loading={ai.isPending}
            error={(ai.error as any)?.message}
            data={ai.data}
        />
      </div>
    </>
  );
}
