import { FormEvent, useState } from "react";
import { PageShell } from "../components/PageShell";
import { api } from "../lib/api";

interface TerminalResponse {
  command_id: string;
  requires_approval: boolean;
  approved: boolean | null;
  return_code: number | null;
  stdout: string;
  stderr: string;
}

export function TerminalPage() {
  const [cwd, setCwd] = useState("/home/ahmad/AI");
  const [command, setCommand] = useState("ls -la");
  const [approved, setApproved] = useState(false);
  const [result, setResult] = useState<TerminalResponse | null>(null);

  async function run(event: FormEvent): Promise<void> {
    event.preventDefault();
    const response = await api.post<TerminalResponse>("/terminal/execute", {
      cwd,
      command,
      approved,
      timeout_seconds: 300,
    });
    setResult(response.data);
  }

  return (
    <PageShell title="Terminal" subtitle="Secure terminal agent with user approval for mutating/system/network commands.">
      <form className="terminal-form" onSubmit={run}>
        <input value={cwd} onChange={(event) => setCwd(event.target.value)} />
        <input value={command} onChange={(event) => setCommand(event.target.value)} />
        <label>
          <input type="checkbox" checked={approved} onChange={(event) => setApproved(event.target.checked)} />
          Approve if command requires approval
        </label>
        <button type="submit">Execute</button>
      </form>
      {result && (
        <article className="card">
          <p>Command ID: {result.command_id}</p>
          <p>Requires Approval: {String(result.requires_approval)}</p>
          <p>Approved: {String(result.approved)}</p>
          <p>Return Code: {result.return_code ?? "pending"}</p>
          <pre>{result.stdout || "<no stdout>"}</pre>
          {result.stderr ? <pre>{result.stderr}</pre> : null}
        </article>
      )}
    </PageShell>
  );
}
