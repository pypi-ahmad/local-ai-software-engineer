import { FormEvent, useState } from "react";
import { PageShell } from "../components/PageShell";
import { api } from "../lib/api";
import { notify } from "../lib/notifications";

export function CodeExplorerPage() {
  const [repositoryId, setRepositoryId] = useState("");
  const [query, setQuery] = useState("");
  const [rows, setRows] = useState<Array<{ path: string; preview: string }>>([]);

  async function explore(event: FormEvent): Promise<void> {
    event.preventDefault();
    const response = await api.post<Array<{ path: string; preview: string }>>("/search", {
      repository_id: repositoryId,
      query,
      mode: "symbol",
      limit: 50,
    });
    setRows(response.data);
  }

  return (
    <PageShell title="Code Explorer" subtitle="Find symbols/files and inspect snippets from indexed repositories.">
      <form className="inline-form" onSubmit={explore}>
        <input placeholder="Repository ID" required value={repositoryId} onChange={(e) => setRepositoryId(e.target.value)} />
        <input placeholder="Symbol or file query" required value={query} onChange={(e) => setQuery(e.target.value)} />
        <button type="submit">Explore</button>
      </form>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Path</th>
              <th>Preview</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row, idx) => (
              <tr key={`${row.path}-${idx}`}>
                <td>{row.path}</td>
                <td>{row.preview}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </PageShell>
  );
}

export function ArchitecturePage() {
  const [repositoryId, setRepositoryId] = useState("");
  const [summary, setSummary] = useState<Record<string, unknown> | null>(null);

  async function loadSummary(): Promise<void> {
    const response = await api.get<Record<string, unknown>>(`/architecture/${repositoryId}/summary`);
    setSummary(response.data);
  }

  return (
    <PageShell title="Architecture" subtitle="Repository architecture summary driven by indexed graph metadata.">
      <div className="inline-form">
        <input placeholder="Repository ID" value={repositoryId} onChange={(e) => setRepositoryId(e.target.value)} />
        <button type="button" onClick={loadSummary}>Load Summary</button>
      </div>
      {summary ? <pre>{JSON.stringify(summary, null, 2)}</pre> : null}
    </PageShell>
  );
}

export function UMLPage() {
  const [repositoryId, setRepositoryId] = useState("");
  const [mermaid, setMermaid] = useState("");

  async function generate(): Promise<void> {
    const response = await api.get<{ mermaid: string }>(`/architecture/${repositoryId}/mermaid`);
    setMermaid(response.data.mermaid);
  }

  return (
    <PageShell title="UML" subtitle="Mermaid output for class/module relationships. Export via Mermaid renderer.">
      <div className="inline-form">
        <input placeholder="Repository ID" value={repositoryId} onChange={(e) => setRepositoryId(e.target.value)} />
        <button type="button" onClick={generate}>Generate Mermaid</button>
      </div>
      {mermaid ? <pre>{mermaid}</pre> : null}
    </PageShell>
  );
}

export function DependencyGraphPage() {
  const [repositoryId, setRepositoryId] = useState("");
  const [graph, setGraph] = useState<Record<string, unknown> | null>(null);

  async function generate(): Promise<void> {
    const response = await api.get<Record<string, unknown>>(`/architecture/${repositoryId}/dependency-graph`);
    setGraph(response.data);
  }

  return (
    <PageShell title="Dependency Graph" subtitle="Dependency edges extracted from imports and project graph metadata.">
      <div className="inline-form">
        <input placeholder="Repository ID" value={repositoryId} onChange={(e) => setRepositoryId(e.target.value)} />
        <button type="button" onClick={generate}>Load Dependency Graph</button>
      </div>
      {graph ? <pre>{JSON.stringify(graph, null, 2)}</pre> : null}
    </PageShell>
  );
}

export function PullRequestsPage() {
  const [title, setTitle] = useState("Feature Change");
  const [diff, setDiff] = useState("diff --git a/file.py b/file.py\n+print('change')");
  const [result, setResult] = useState<Record<string, unknown> | null>(null);

  async function review(event: FormEvent): Promise<void> {
    event.preventDefault();
    const response = await api.post<Record<string, unknown>>("/pull-requests/review", { title, diff });
    setResult(response.data);
  }

  return (
    <PageShell title="Pull Requests" subtitle="Generate PR summary, risk findings, and review suggestions from diff content.">
      <form className="terminal-form" onSubmit={review}>
        <input value={title} onChange={(e) => setTitle(e.target.value)} />
        <textarea rows={8} value={diff} onChange={(e) => setDiff(e.target.value)} />
        <button type="submit">Review PR</button>
      </form>
      {result ? <pre>{JSON.stringify(result, null, 2)}</pre> : null}
    </PageShell>
  );
}

export function CodeReviewPage() {
  const [repositoryId, setRepositoryId] = useState("");
  const [result, setResult] = useState<Record<string, unknown> | null>(null);

  async function review(): Promise<void> {
    const response = await api.post<Record<string, unknown>>(`/reviews/${repositoryId}`);
    setResult(response.data);
  }

  return (
    <PageShell title="Code Review" subtitle="Correctness/security/performance heuristics with severity-tagged findings.">
      <div className="inline-form">
        <input placeholder="Repository ID" value={repositoryId} onChange={(e) => setRepositoryId(e.target.value)} />
        <button type="button" onClick={review}>Run Review</button>
      </div>
      {result ? <pre>{JSON.stringify(result, null, 2)}</pre> : null}
    </PageShell>
  );
}

export function DocumentationPage() {
  const [repositoryId, setRepositoryId] = useState("");
  const [result, setResult] = useState<Record<string, unknown> | null>(null);

  async function generate(): Promise<void> {
    const response = await api.post<Record<string, unknown>>(`/docs/${repositoryId}`);
    setResult(response.data);
    notify("success", "Documentation generated in target repository.");
  }

  return (
    <PageShell title="Documentation" subtitle="Generate architecture and onboarding documents for indexed repositories.">
      <div className="inline-form">
        <input placeholder="Repository ID" value={repositoryId} onChange={(e) => setRepositoryId(e.target.value)} />
        <button type="button" onClick={generate}>Generate Docs</button>
      </div>
      {result ? <pre>{JSON.stringify(result, null, 2)}</pre> : null}
    </PageShell>
  );
}

export function AgentActivityPage() {
  const [objective, setObjective] = useState("Fix failing tests and update docs");
  const [repositoryPath, setRepositoryPath] = useState("/home/ahmad/AI/local-ai-software-engineer");
  const [result, setResult] = useState<Record<string, unknown> | null>(null);

  async function run(): Promise<void> {
    const response = await api.post<Record<string, unknown>>("/agents/run", {
      objective,
      repository_path: repositoryPath,
    });
    setResult(response.data);
  }

  return (
    <PageShell title="Agent Activity" subtitle="Run supervisor orchestration and inspect generated plan/findings timeline.">
      <div className="terminal-form">
        <input value={objective} onChange={(e) => setObjective(e.target.value)} />
        <input value={repositoryPath} onChange={(e) => setRepositoryPath(e.target.value)} />
        <button type="button" onClick={run}>Run Agents</button>
      </div>
      {result ? <pre>{JSON.stringify(result, null, 2)}</pre> : null}
    </PageShell>
  );
}

export function MemoryPage() {
  const [scope, setScope] = useState<string | undefined>(undefined);
  const [items, setItems] = useState<Record<string, unknown>[]>([]);

  async function load(): Promise<void> {
    const response = await api.get<{ items: Record<string, unknown>[] }>("/memory", { params: { scope } });
    setItems(response.data.items);
  }

  async function clear(): Promise<void> {
    if (!scope) {
      notify("error", "Set scope first (conversation or repository).");
      return;
    }
    await api.post("/memory/clear", { scope });
    notify("info", `Memory scope cleared: ${scope}`);
    await load();
  }

  return (
    <PageShell title="Memory" subtitle="Inspect and clear long-term memory records used for chat context grounding.">
      <div className="inline-form">
        <input placeholder="scope (conversation/repository)" value={scope ?? ""} onChange={(e) => setScope(e.target.value)} />
        <button type="button" onClick={load}>Load Memory</button>
        <button type="button" onClick={clear}>Clear Scope</button>
      </div>
      <pre>{JSON.stringify(items, null, 2)}</pre>
    </PageShell>
  );
}

export function LogsPage() {
  const [timeline, setTimeline] = useState<Record<string, unknown> | null>(null);

  async function load(): Promise<void> {
    const response = await api.get<Record<string, unknown>>("/observability/timeline");
    setTimeline(response.data);
  }

  return (
    <PageShell title="Logs" subtitle="Agent steps and terminal command audit history from observability timeline endpoint.">
      <div className="inline-form">
        <button type="button" onClick={load}>Refresh Timeline</button>
      </div>
      {timeline ? <pre>{JSON.stringify(timeline, null, 2)}</pre> : null}
    </PageShell>
  );
}
