import axios, { AxiosError } from "axios";
import type { CreateNote, Note, SearchRequest, SearchResponse, UpdateNote } from "./types";

const baseURL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1";

type AskPayload = SearchRequest & { audio?: Blob };

export const api = axios.create({
  baseURL,
  timeout: 30000
});

api.interceptors.response.use(
  (r) => r,
  (error: AxiosError) => {
    const traceId = error.response?.headers?.["x-request-id"];
    const message =
      (error.response?.data as any)?.message ||
      error.message ||
      "An unexpected error occurred";
    return Promise.reject({ ...error, traceId, message });
  }
);

// Notes
export async function listNotes(): Promise<Note[]> {
  const { data } = await api.get("/notes");
  return data.items ?? data;
}

export async function createNote(payload: CreateNote): Promise<Note> {
  const { data } = await api.post("/notes", payload);
  return data;
}

export async function updateNote(id: string, payload: UpdateNote): Promise<Note> {
  const { data } = await api.put(`/notes/${id}`, payload);
  return data;
}

export async function deleteNote(id: string): Promise<void> {
  await api.delete(`/notes/${id}`);
}

// AI search
export async function askAI(body: AskPayload): Promise<SearchResponse> {
  // Se tiver áudio, usar multipart
  if (body.audio) {
    const formData = new FormData();
    if (body.question) formData.append("question", body.question);
    if (body.top_k != null) formData.append("top_k", String(body.top_k));
    formData.append("audio", body.audio, "audio.webm");
    const { data } = await api.post("/rag/ask", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });
    return data;
  }
  // Caso só texto
  const jsonBody: SearchRequest = {
    question: body.question,
    top_k: body.top_k,
  };
  const { data } = await api.post("/rag/ask", jsonBody);
  return data;
}