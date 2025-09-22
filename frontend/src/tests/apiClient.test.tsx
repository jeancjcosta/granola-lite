import { describe, it, expect, afterEach, vi } from "vitest";
import axios from "axios";
import { askAI, createNote, listNotes } from "../api/client";

vi.mock("axios", () => {
  const instance = {
    get: vi.fn(),
    post: vi.fn(),
    interceptors: { response: { use: vi.fn() } }
  };
  return {
    default: {
      create: vi.fn(() => instance)
    }
  };
});

function getAxiosInstance() {
  // primeira chamada a create()
  return (axios as any).create.mock.results[0].value;
}

afterEach(() => {
  const inst = getAxiosInstance();
  inst.get.mockReset();
  inst.post.mockReset();
});

describe("api client", () => {
  it("lists notes", async () => {
    const inst = getAxiosInstance();
    inst.get.mockResolvedValueOnce({ data: [{ id: "1" }] });
    const res = await listNotes();
    expect(res).toEqual([{ id: "1" }]);
  });

  it("creates note", async () => {
    const inst = getAxiosInstance();
    inst.post.mockResolvedValueOnce({ data: { id: "2", title: "t" } });
    const res = await createNote({ title: "t", content: "c" });
    expect(res.id).toBe("2");
  });

  it("asks AI", async () => {
    const inst = getAxiosInstance();
    inst.post.mockResolvedValueOnce({
      data: { answer: "ok", citations: [], diagnostics: { top_k: 6, scores: [], tokens_used: 10 } }
    });
    const res = await askAI({ question: "hi", top_k: 5 });
    expect(res.answer).toBe("ok");
  });
});
