export type Note = {
  id: string;
  title: string;
  content: string;
  created_at: string;
  updated_at: string;
  tags?: string[];
};

export type CreateNote = {
  title: string;
  content: string;
  tags?: string[];
};

export type UpdateNote = Partial<CreateNote>;

export type SearchRequest = {
  question?: string;
  top_k?: number;
  audio?: Blob;
  filters?: Record<string, unknown>;
};

export type Citation = { title: string; source: string; chunk_index: number };

export type SearchResponse = {
  answer?: string;
  citations?: Array<{
    title: string;
    chunk_index: number;
    source: string;
  }>;
  retrieval?: {
    top_k?: number;
    scores?: number[];
    tokens_used?: number;
  };
};
