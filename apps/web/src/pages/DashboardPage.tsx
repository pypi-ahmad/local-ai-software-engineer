import { PageShell } from "../components/PageShell";

export function DashboardPage() {
  return (
    <PageShell
      title="Dashboard"
      subtitle="Runtime status, active repositories, indexing health, and agent execution summary."
    >
      <div className="card-grid">
        <article className="card">
          <h3>System Status</h3>
          <p>API, DB, Redis, Ollama connectivity visible from observability endpoints.</p>
        </article>
        <article className="card">
          <h3>GPU Utilization</h3>
          <p>Live NVIDIA snapshot integrated with backend runtime metrics.</p>
        </article>
        <article className="card">
          <h3>Execution Timeline</h3>
          <p>Agent runs, terminal commands, and generated artifacts in one timeline.</p>
        </article>
      </div>
    </PageShell>
  );
}
