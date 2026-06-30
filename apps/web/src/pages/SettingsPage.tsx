import { FormEvent, useState } from "react";
import { PageShell } from "../components/PageShell";
import { api, setAccessToken } from "../lib/api";
import { notify } from "../lib/notifications";

interface AuthResponse {
  access_token: string;
  token_type: string;
}

export function SettingsPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [token, setToken] = useState(localStorage.getItem("lse_token") ?? "");

  async function bootstrap(event: FormEvent): Promise<void> {
    event.preventDefault();
    const response = await api.post<AuthResponse>("/auth/bootstrap", { email, password });
    applyToken(response.data.access_token);
    notify("success", "Admin bootstrapped and token stored.");
  }

  async function login(event: FormEvent): Promise<void> {
    event.preventDefault();
    const response = await api.post<AuthResponse>("/auth/login", { email, password });
    applyToken(response.data.access_token);
    notify("success", "Login successful.");
  }

  function clearToken(): void {
    localStorage.removeItem("lse_token");
    setAccessToken(null);
    setToken("");
    notify("info", "Access token cleared.");
  }

  function applyToken(newToken: string): void {
    localStorage.setItem("lse_token", newToken);
    setAccessToken(newToken);
    setToken(newToken);
  }

  return (
    <PageShell title="Settings" subtitle="Authentication, command guard, and runtime routing preferences.">
      <form className="inline-form" onSubmit={login}>
        <input type="email" placeholder="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
        <input type="password" placeholder="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
        <button type="submit">Login</button>
        <button type="button" onClick={bootstrap}>Bootstrap Admin</button>
        <button type="button" onClick={clearToken}>Clear Token</button>
      </form>
      <article className="card">
        <h3>Stored Token</h3>
        <p>{token ? `${token.slice(0, 24)}...` : "No token set"}</p>
      </article>
    </PageShell>
  );
}
