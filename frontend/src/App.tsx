import { useEffect, useState } from "react";
import {
  Activity,
  BookOpen,
  CheckCircle2,
  ChevronRight,
  CircleHelp,
  Clock3,
  FileText,
  HeartPulse,
  History,
  Menu,
  MessageSquareText,
  Plus,
  Search,
  Send,
  ShieldCheck,
  ShieldAlert,
  Sparkles,
  Stethoscope,
  Wifi,
  WifiOff,
  X,
} from "lucide-react";

import { askQuestion, checkBackendHealth } from "./services/api";
import type { QAResponse } from "./types/api";
import "./App.css";

const SUGGESTED_QUESTIONS = [
  "When should hand hygiene be performed?",
  "How should PPE be selected for exposure risk?",
  "What is the hierarchy of clinical evidence?",
  "What is shared decision making?",
  "How should cold chain be managed in vaccination?",
];

const LOW_CONFIDENCE_QUERIES = [
  "What is the capital of Japan?",
  "What is the current stock price of NVIDIA?",
  "What are the symptoms and treatment of diabetes?",
  "Tell me about health.",
  "When should hand hygiene be performed and what antibiotic dosage should I take?",
];

type Page = "assistant" | "evaluation" | "about";

interface HistoryItem {
  question: string;
  timestamp: string;
}

function App() {
  const [page, setPage] = useState<Page>("assistant");
  const [question, setQuestion] = useState("");
  const [topK, setTopK] = useState(5);
  const [result, setResult] = useState<QAResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [backendOnline, setBackendOnline] = useState(false);
  const [error, setError] = useState("");
  const [history, setHistory] = useState<HistoryItem[]>([]);
  const [sidebarOpen, setSidebarOpen] = useState(true);

  useEffect(() => {
    let active = true;

    const checkConnection = async () => {
      const connected = await checkBackendHealth();
      if (active) setBackendOnline(connected);
    };

    void checkConnection();
    const interval = window.setInterval(checkConnection, 10000);

    return () => {
      active = false;
      window.clearInterval(interval);
    };
  }, []);

  const handleSubmit = async (selectedQuestion?: string) => {
    const query = (selectedQuestion ?? question).trim();
    if (!query || loading) return;

    setPage("assistant");
    setQuestion(query);
    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await askQuestion({ question: query, top_k: topK });
      setResult(response);
      setHistory((previous) => [
        { question: query, timestamp: new Date().toLocaleTimeString() },
        ...previous.filter((item) => item.question !== query),
      ]);
    } catch (err) {
      setError(
        "Unable to process your question. Check that the FastAPI backend is running."
      );
      console.error("QA request failed:", err);
    } finally {
      setLoading(false);
    }
  };

  const startNewQuery = () => {
    setPage("assistant");
    setQuestion("");
    setResult(null);
    setError("");
  };

  const navigate = (nextPage: Page) => {
    setPage(nextPage);
    setError("");
  };

  const pageTitle =
    page === "assistant"
      ? "Guideline assistant"
      : page === "evaluation"
        ? "Evaluation overview"
        : "About project";

  return (
    <div className="app-shell">
      {sidebarOpen && (
        <aside className="sidebar">
          <div className="brand">
            <div className="brand-icon"><HeartPulse size={23} /></div>
            <div>
              <div className="brand-name">CareGuidelines</div>
              <div className="brand-caption">AI RESEARCH ASSISTANT</div>
            </div>
            <button
              className="icon-button sidebar-close"
              onClick={() => setSidebarOpen(false)}
              aria-label="Close sidebar"
            >
              <X size={18} />
            </button>
          </div>

          <button className="new-query-button" onClick={startNewQuery}>
            <Plus size={18} /> New query
          </button>

          <div className="sidebar-label">WORKSPACE</div>
          <button
            className={`sidebar-link ${page === "assistant" ? "active" : ""}`}
            onClick={() => navigate("assistant")}
          >
            <MessageSquareText size={18} /> Guideline assistant
          </button>
          <button
            className={`sidebar-link ${page === "evaluation" ? "active" : ""}`}
            onClick={() => navigate("evaluation")}
          >
            <Activity size={18} /> Evaluation overview
          </button>
          <button
            className={`sidebar-link ${page === "about" ? "active" : ""}`}
            onClick={() => navigate("about")}
          >
            <BookOpen size={18} /> About project
          </button>

          <div className="sidebar-divider" />

          {page === "assistant" && (
            <>
              <div className="sidebar-label"><History size={14} /> RECENT QUERIES</div>
              <div className="history-list">
                {history.length === 0 ? (
                  <p className="empty-history">Your recent queries will appear here.</p>
                ) : (
                  history.slice(0, 5).map((item, index) => (
                    <button
                      className="history-item"
                      key={`${item.question}-${index}`}
                      onClick={() => {
                        setQuestion(item.question);
                        void handleSubmit(item.question);
                      }}
                    >
                      <MessageSquareText size={15} />
                      <span>{item.question}</span>
                    </button>
                  ))
                )}
              </div>
            </>
          )}

          <div className="sidebar-footer">
            <div className="sidebar-footer-icon"><ShieldCheck size={19} /></div>
            <div>
              <strong>Evidence-first AI</strong>
              <p>Answers grounded in guidelines</p>
            </div>
          </div>
        </aside>
      )}

      <main className="main-area">
        <header className="topbar">
          <div className="topbar-left">
            {!sidebarOpen && (
              <button
                className="icon-button"
                onClick={() => setSidebarOpen(true)}
                aria-label="Open sidebar"
              >
                <Menu size={20} />
              </button>
            )}
            <div className="breadcrumb">
              Workspace <ChevronRight size={14} /> <strong>{pageTitle}</strong>
            </div>
          </div>
          <div className={`connection-status ${backendOnline ? "online" : "offline"}`}>
            {backendOnline ? <Wifi size={15} /> : <WifiOff size={15} />}
            {backendOnline ? "Backend connected" : "Backend disconnected"}
          </div>
        </header>

        <div className="content-area">
          {page === "assistant" && (
            <>
              <section className="hero-section compact-hero">
                <div className="eyebrow"><Sparkles size={14} /> RAPID QUERY AND VALIDATION SYSTEM</div>
                <h1>Healthcare Guidelines <span>Assistant</span></h1>
                <p className="hero-description">
                  Retrieve guideline-based answers with supporting citations and evidence validation.
                </p>
              </section>

              <section className="query-card">
                <div className="query-heading">
                  <div className="query-icon"><Stethoscope size={20} /></div>
                  <div>
                    <h2>Ask a guideline question</h2>
                    <p>Search the available healthcare guideline corpus.</p>
                  </div>
                </div>

                <textarea
                  value={question}
                  onChange={(event) => setQuestion(event.target.value)}
                  onKeyDown={(event) => {
                    if (event.key === "Enter" && !event.shiftKey && !event.nativeEvent.isComposing) {
                      event.preventDefault();
                      void handleSubmit();
                    }
                  }}
                  placeholder="e.g. When should hand hygiene be performed?"
                  rows={2}
                  disabled={loading}
                />

                <div className="query-controls">
                  <label className="topk-control">
                    Retrieved passages
                    <select value={topK} onChange={(event) => setTopK(Number(event.target.value))}>
                      {[3, 5, 7, 10].map((value) => (
                        <option key={value} value={value}>{value}</option>
                      ))}
                    </select>
                  </label>
                  <button
                    className="search-button"
                    onClick={() => void handleSubmit()}
                    disabled={!question.trim() || loading}
                  >
                    {loading ? <span className="spinner" /> : <Send size={17} />}
                    {loading ? "Searching..." : "Search guidelines"}
                  </button>
                </div>
              </section>

              {!result && !loading && (
                <section className="suggestions-section compact-suggestions">
                  <div className="section-heading"><Sparkles size={16} /> Suggested questions</div>
                  <div className="suggestion-list">
                    {SUGGESTED_QUESTIONS.map((item) => (
                      <button
                        key={item}
                        className="suggestion-chip"
                        onClick={() => {
                          setQuestion(item);
                          void handleSubmit(item);
                        }}
                      >
                        <Search size={14} /> {item} <ChevronRight size={15} />
                      </button>
                    ))}
                  </div>
                </section>
              )}

              {loading && (
                <div className="loading-card">
                  <div className="loading-orb"><Activity size={23} /></div>
                  <strong>Analyzing healthcare guidelines</strong>
                  <p>Retrieving relevant evidence and validating the answer...</p>
                </div>
              )}

              {error && (
                <div className="error-card">
                  <ShieldAlert size={20} />
                  <div><strong>Request failed</strong><p>{error}</p></div>
                </div>
              )}

              {result && (
                <section className="results-section compact-results">
                  <div className="results-heading">
                    <div>
                      <div className="section-heading"><Sparkles size={16} /> Query result</div>
                      <p>Evidence retrieved from your guideline corpus.</p>
                    </div>
                    <button className="text-button" onClick={startNewQuery}><Plus size={16} /> New query</button>
                  </div>

                  <div className="answer-card">
                    <div className="answer-card-header">
                      <div className="answer-title">
                        <div className="answer-icon"><FileText size={19} /></div>
                        <div>
                          <h2>Generated answer</h2>
                          <p>Extracted from retrieved guideline evidence</p>
                        </div>
                      </div>
                      <span className={`status-badge ${result.status === "validated" ? "status-validated" : "status-review"}`}>
                        {result.status === "validated" ? <ShieldCheck size={15} /> : <ShieldAlert size={15} />}
                        {result.status === "validated" ? "Validated" : "Needs review"}
                      </span>
                    </div>

                    <div className="answer-text">{result.answer}</div>
                    <div className="confidence-area">
                      <div className="confidence-label">
                        <span>Evidence confidence</span>
                        <strong>{(result.confidence * 100).toFixed(1)}%</strong>
                      </div>
                      <div className="confidence-track">
                        <div
                          className="confidence-fill"
                          style={{ width: `${Math.min(100, Math.max(0, result.confidence * 100))}%` }}
                        />
                      </div>
                    </div>
                    {result.status === "needs_review" && (
                      <div className="review-notice">
                        <ShieldAlert size={18} />
                        This answer could not be sufficiently validated against the available guidelines. Review the source material before relying on it.
                      </div>
                    )}
                  </div>

                  <div className="citations-section">
                    <div className="section-heading">
                      <BookOpen size={17} /> Source citations
                      <span className="citation-count">{result.citations.length}</span>
                    </div>
                    {result.citations.length === 0 ? (
                      <div className="empty-citations">No supporting citations were returned.</div>
                    ) : (
                      <div className="citation-list">
                        {result.citations.map((citation, index) => (
                          <div className="citation-card" key={`${citation.path}-${citation.section}-${index}`}>
                            <div className="citation-file-icon"><FileText size={19} /></div>
                            <div className="citation-info">
                              <strong>{citation.path}</strong>
                              <span>Section: {citation.section}</span>
                            </div>
                            <div className="citation-score">
                              <span>Retrieval score</span>
                              <strong>{citation.score.toFixed(3)}</strong>
                            </div>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>

                  <div className="disclaimer">
                    <CircleHelp size={17} />
                    This assistant provides information from its available guideline corpus. It is not a substitute for professional medical judgement.
                  </div>
                </section>
              )}
            </>
          )}

          {page === "evaluation" && (
            <section className="info-page">
              <div className="eyebrow"><Activity size={14} /> SYSTEM PERFORMANCE</div>
              <h1 className="page-title">Evaluation overview</h1>
              <p className="page-intro">Recorded results from the project's evaluation scripts and test cases.</p>

              <div className="metric-grid">
                <div className="metric-card">
                  <span>Mean Precision@5</span>
                  <strong>0.950</strong>
                  <small>Target ≥ 0.650 · 8 retrieval questions</small>
                </div>
                <div className="metric-card">
                  <span>Validation pass rate</span>
                  <strong>100%</strong>
                  <small>Target ≥ 80% · 5/5 supported questions</small>
                </div>
                <div className="metric-card">
                  <span>Mean confidence</span>
                  <strong>0.453</strong>
                  <small>Across all 10 validation questions</small>
                </div>
                <div className="metric-card">
                  <span>API reliability</span>
                  <strong>5/5</strong>
                  <small>All tested request scenarios passed</small>
                </div>
              </div>

              <div className="info-card">
                <h2>Validation results</h2>
                <p>10/10 expected response statuses matched. Mean confidence for the five supported questions was 0.907. The validation threshold is 0.6.</p>
              </div>

              <div className="info-card">
                <h2>Low-confidence queries</h2>
                <p className="muted-copy">These five test questions returned <code>needs_review</code> with confidence 0.000.</p>
                <ol className="review-query-list">
                  {LOW_CONFIDENCE_QUERIES.map((item) => <li key={item}>{item}</li>)}
                </ol>
              </div>

              <p className="evaluation-note">
                These are recorded test results, not live metrics. Retrieval relevance was measured by expected source filename matching. Confidence is a heuristic evidence-coverage score, not a probability of clinical correctness.
              </p>
            </section>
          )}

          {page === "about" && (
            <section className="info-page">
              <div className="eyebrow"><BookOpen size={14} /> PROJECT INFORMATION</div>
              <h1 className="page-title">About the project</h1>
              <p className="page-intro">
                Healthcare Guidelines RAG Assistant — Rapid Query and Validation System.
              </p>

              <div className="info-card">
                <h2>Project objective</h2>
                <p>Retrieve relevant passages from a synthetic healthcare guideline corpus, produce extractive answers with source citations, and validate each answer against retrieved evidence. When evidence is insufficient, the system returns <code>needs_review</code>.</p>
              </div>

              <div className="info-card">
                <h2>How it works</h2>
                <ol className="process-list">
                  <li>Load synthetic Markdown healthcare guideline documents.</li>
                  <li>Split documents into passages and generate deterministic 256-dimensional embeddings.</li>
                  <li>Retrieve passages using FAISS and lexical reranking.</li>
                  <li>Extract an answer from retrieved evidence.</li>
                  <li>Calculate evidence coverage and return citations, confidence and validation status.</li>
                </ol>
              </div>

              <div className="info-card">
                <h2>Technology</h2>
                <div className="technology-list">
                  <span>Python</span><span>FastAPI</span><span>FAISS</span>
                  <span>React</span><span>TypeScript</span><span>Vite</span>
                </div>
              </div>

              <div className="project-warning">
                <ShieldAlert size={18} />
                This educational project uses a synthetic guideline corpus. It is not a clinical decision-support system and must not replace professional medical judgement.
              </div>
            </section>
          )}

          <footer className="page-footer">
            <span>Healthcare Guidelines RAG Assistant</span>
            <span><Clock3 size={13} /> Evidence-based retrieval system</span>
          </footer>
        </div>
      </main>
    </div>
  );
}

export default App;
