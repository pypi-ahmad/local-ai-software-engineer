import { FormEvent, useState } from "react";
import { PageShell } from "../components/PageShell";
import { api } from "../lib/api";

interface ResultRow {
  path: string;
  language: string | null;
  score: number;
  preview: string;
}

export function SearchPage() {
  const [repositoryId, setRepositoryId] = useState("");
  const [query, setQuery] = useState("");
  const [mode, setMode] = useState("hybrid");
  const [results, setResults] = useState<ResultRow[]>([]);

  async function runSearch(event: FormEvent): Promise<void> {
    event.preventDefault();
    const response = await api.post<ResultRow[]>("/search", { repository_id: repositoryId, query, mode, limit: 30 });
    setResults(response.data);
  }

  return (
    <PageShell title="Search" subtitle="Keyword, semantic, hybrid, and symbol search across indexed repositories.">
      <form className="inline-form" onSubmit={runSearch}>
        <input placeholder="Repository ID" required value={repositoryId} onChange={(e) => setRepositoryId(e.target.value)} />
        <input placeholder="Search query" required value={query} onChange={(e) => setQuery(e.target.value)} />
        <select value={mode} onChange={(e) => setMode(e.target.value)}>
          <option value="keyword">keyword</option>
          <option value="semantic">semantic</option>
          <option value="hybrid">hybrid</option>
          <option value="symbol">symbol</option>
        </select>
        <button type="submit">Search</button>
      </form>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Path</th>
              <th>Language</th>
              <th>Score</th>
              <th>Preview</th>
            </tr>
          </thead>
          <tbody>
            {results.map((row, idx) => (
              <tr key={`${row.path}-${idx}`}>
                <td>{row.path}</td>
                <td>{row.language ?? "-"}</td>
                <td>{row.score.toFixed(3)}</td>
                <td>{row.preview}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </PageShell>
  );
}
