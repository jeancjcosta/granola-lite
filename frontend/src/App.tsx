import React from "react";
import Home from "./pages/Home";
import ErrorBoundary from "./components/ErrorBoundary";

export default function App() {
  return (
    <ErrorBoundary>
      <div className="app">
        <header className="header" role="banner">
          <h1 tabIndex={0}>RAG Notes</h1>
        </header>
        <main id="main" className="container" role="main">
          <Home />
        </main>
        <footer className="footer" role="contentinfo" aria-label="Footer">
          <p>
            Built for demo: React + TS + React Query + accessible UI. API base:
            {` ${import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1"}`}
          </p>
        </footer>
      </div>
    </ErrorBoundary>
  );
}