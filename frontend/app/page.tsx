"use client";

import { FormEvent, useState } from "react";

type EstimatedFee = {
  eur: string;
  gbp: string;
  krw: string;
};

type Reliability = {
  level: string;
  reason: string;
};

type SourceArticle = {
  title: string;
  publisher: string;
  url: string;
  published_at: string;
};

type TransferSummaryResponse = {
  query: string;
  player_name: string;
  current_club: string;
  linked_clubs: string[];
  transfer_possibility: string;
  estimated_fee: EstimatedFee;
  summary: string;
  reliability: Reliability;
  expected_impact: string;
  sources: SourceArticle[];
};

export default function Home() {
  const [query, setQuery] = useState("");
  const [result, setResult] = useState<TransferSummaryResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    const trimmedQuery = query.trim();
    if (!trimmedQuery) {
      setError("Please enter a player or club name.");
      setResult(null);
      return;
    }

    setIsLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch("http://127.0.0.1:8000/transfer-summary", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ query: trimmedQuery }),
      });

      if (!response.ok) {
        throw new Error("The backend returned an error.");
      }

      const data: TransferSummaryResponse = await response.json();
      setResult(data);
    } catch {
      setError(
        "Could not load the transfer summary. Make sure the backend is running at http://127.0.0.1:8000.",
      );
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <main className="page">
      <section className="intro">
        <h1>Transformer Markt</h1>
        <p>Football transfer news summarized by AI</p>
      </section>

      <form className="searchForm" onSubmit={handleSubmit}>
        <label htmlFor="query">Player or club name</label>
        <div className="searchRow">
          <input
            id="query"
            type="text"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Kim Min-jae"
          />
          <button type="submit" disabled={isLoading}>
            {isLoading ? "Searching..." : "Search"}
          </button>
        </div>
      </form>

      {error && <p className="error">{error}</p>}

      {result && (
        <section className="resultCard">
          <div className="cardHeader">
            <div>
              <p className="eyebrow">Transfer summary</p>
              <h2>{result.player_name}</h2>
            </div>
            <span className="possibility">{result.transfer_possibility}</span>
          </div>

          <div className="grid">
            <div>
              <h3>Current club</h3>
              <p>{result.current_club}</p>
            </div>
            <div>
              <h3>Linked clubs</h3>
              <p>{result.linked_clubs.join(", ")}</p>
            </div>
          </div>

          <div>
            <h3>Estimated fee</h3>
            <div className="feeGrid">
              <span>{result.estimated_fee.eur}</span>
              <span>{result.estimated_fee.gbp}</span>
              <span>{result.estimated_fee.krw}</span>
            </div>
          </div>

          <div>
            <h3>Summary</h3>
            <p>{result.summary}</p>
          </div>

          <div>
            <h3>Reliability: {result.reliability.level}</h3>
            <p>{result.reliability.reason}</p>
          </div>

          <div>
            <h3>Expected impact</h3>
            <p>{result.expected_impact}</p>
          </div>

          <div>
            <h3>Sources</h3>
            <ul className="sourceList">
              {result.sources.map((source) => (
                <li key={source.url}>
                  <a href={source.url} target="_blank" rel="noreferrer">
                    {source.title}
                  </a>
                  <span>
                    {source.publisher} · {source.published_at}
                  </span>
                </li>
              ))}
            </ul>
          </div>
        </section>
      )}
    </main>
  );
}
