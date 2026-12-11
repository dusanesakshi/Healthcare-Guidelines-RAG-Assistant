
export interface QACitation {
  path: string;
  section: string;
  score: number;
}

export interface QARequest {
  question: string;
  top_k: number;
}

export interface QAResponse {
  answer: string;
  citations: QACitation[];
  confidence: number;
  status: "validated" | "needs_review";
}
