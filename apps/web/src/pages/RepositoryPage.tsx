import { DragEvent, FormEvent, useState } from "react";
import { PageShell } from "../components/PageShell";
import { api } from "../lib/api";
import { notify } from "../lib/notifications";

interface RepositoryProfile {
  id: string;
  name: string;
  path: string;
  language_summary: Record<string, number>;
  framework_summary: string[];
  package_manager: string | null;
}

export function RepositoryPage() {
  const [items, setItems] = useState<RepositoryProfile[]>([]);
  const [name, setName] = useState("");
  const [path, setPath] = useState("");

  async function load(): Promise<void> {
    const response = await api.get<RepositoryProfile[]>("/repos");
    setItems(response.data);
  }

  async function add(event: FormEvent): Promise<void> {
    event.preventDefault();
    await api.post("/repos", { name, path });
    setName("");
    setPath("");
    await load();
    notify("success", "Repository registered.");
  }

  async function indexRepo(repositoryId: string): Promise<void> {
    await api.post(`/repos/${repositoryId}/index`);
    await load();
    notify("success", "Repository indexing completed.");
  }

  function onDrop(event: DragEvent<HTMLDivElement>): void {
    event.preventDefault();
    const uri = event.dataTransfer.getData("text/uri-list");
    if (uri.startsWith("file://")) {
      const parsed = decodeURI(uri.replace("file://", "").split("\n")[0].trim());
      setPath(parsed);
      if (!name) {
        setName(parsed.split("/").filter(Boolean).pop() ?? "repo");
      }
      notify("info", "Repository path captured from drag-drop.");
    }
  }

  return (
    <PageShell title="Repository Browser" subtitle="Open local repositories, index code graph, and inspect discovered metadata.">
      <div className="drop-zone" onDragOver={(e) => e.preventDefault()} onDrop={onDrop}>
        Drop local folder from file manager here to auto-fill repository path.
      </div>
      <form className="inline-form" onSubmit={add}>
        <input required placeholder="Repository name" value={name} onChange={(e) => setName(e.target.value)} />
        <input required placeholder="/absolute/path/to/repo" value={path} onChange={(e) => setPath(e.target.value)} />
        <button type="submit">Add</button>
        <button type="button" onClick={load}>Refresh</button>
      </form>
      <div className="card-grid">
        {items.map((item) => (
          <article className="card" key={item.id}>
            <h3>{item.name}</h3>
            <p>{item.path}</p>
            <p>Frameworks: {item.framework_summary.join(", ") || "none"}</p>
            <p>Package Manager: {item.package_manager ?? "unknown"}</p>
            <button type="button" onClick={() => indexRepo(item.id)}>Index Repository</button>
          </article>
        ))}
      </div>
    </PageShell>
  );
}
