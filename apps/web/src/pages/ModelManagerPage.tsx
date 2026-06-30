import { useState } from "react";
import { PageShell } from "../components/PageShell";
import { api } from "../lib/api";

interface ModelInfo {
  name: string;
  size_gb: number;
  capabilities: string[];
}

export function ModelManagerPage() {
  const [rows, setRows] = useState<ModelInfo[]>([]);
  const [taskType, setTaskType] = useState("code");
  const [decision, setDecision] = useState<{ model: string; reason: string } | null>(null);

  async function loadModels(): Promise<void> {
    const response = await api.get<{ models: ModelInfo[] }>("/models");
    setRows(response.data.models);
  }

  async function routeTask(): Promise<void> {
    const response = await api.get<{ model: string; reason: string }>(`/models/route/${taskType}`);
    setDecision(response.data);
  }

  return (
    <PageShell title="Model Manager" subtitle="Discover local Ollama models and inspect dynamic routing decisions.">
      <div className="inline-form">
        <button type="button" onClick={loadModels}>Refresh Models</button>
        <input value={taskType} onChange={(e) => setTaskType(e.target.value)} />
        <button type="button" onClick={routeTask}>Route Task</button>
      </div>
      {decision && (
        <article className="card">
          <h3>Routing Decision</h3>
          <p>{decision.model}</p>
          <p>{decision.reason}</p>
        </article>
      )}
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Name</th>
              <th>Size (GB)</th>
              <th>Capabilities</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr key={row.name}>
                <td>{row.name}</td>
                <td>{row.size_gb.toFixed(2)}</td>
                <td>{row.capabilities.join(", ")}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </PageShell>
  );
}
