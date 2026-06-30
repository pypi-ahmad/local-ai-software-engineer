import { ChangeEvent, FormEvent, useMemo, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import rehypeHighlight from "rehype-highlight";
import { PageShell } from "../components/PageShell";
import { notify } from "../lib/notifications";

interface ChatMessage {
  role: "user" | "assistant";
  content: string;
}

interface Attachment {
  name: string;
  content: string;
}

export function ChatPage() {
  const apiBaseUrl = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:18000/api/v1";
  const [message, setMessage] = useState("");
  const [streaming, setStreaming] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [attachments, setAttachments] = useState<Attachment[]>([]);

  const canSend = useMemo(() => message.trim().length > 0 && !streaming, [message, streaming]);

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    if (!canSend) {
      return;
    }

    const userText = message.trim();
    setMessage("");
    setStreaming(true);
    setMessages((prev) => [...prev, { role: "user", content: userText }, { role: "assistant", content: "" }]);

    const token = localStorage.getItem("lse_token") ?? "";
    const response = await fetch(`${apiBaseUrl}/chat/stream`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({
        session_id: sessionId,
        message: userText,
        task_type: "code",
        attachments,
      }),
    });
    if (!response.ok) {
      setStreaming(false);
      notify("error", `Chat request failed (${response.status}).`);
      return;
    }

    const reader = response.body?.getReader();
    if (!reader) {
      setStreaming(false);
      notify("error", "No stream reader available.");
      return;
    }

    const decoder = new TextDecoder();
    let buffer = "";
    while (true) {
      const { value, done } = await reader.read();
      if (done) {
        break;
      }
      buffer += decoder.decode(value, { stream: true });
      const chunks = buffer.split("\n\n");
      buffer = chunks.pop() ?? "";
      for (const chunk of chunks) {
        const lines = chunk.split("\n");
        const event = lines.find((line) => line.startsWith("event:"))?.replace("event:", "").trim();
        const data = lines.find((line) => line.startsWith("data:"))?.replace("data:", "").trim();
        if (!event || !data) {
          continue;
        }
        if (event === "token") {
          const parsed = JSON.parse(data) as { token: string };
          setMessages((prev) => {
            const copy = [...prev];
            const last = copy[copy.length - 1];
            if (last?.role === "assistant") {
              last.content += parsed.token;
            }
            return copy;
          });
        }
        if (event === "done") {
          const parsed = JSON.parse(data) as { session_id: string };
          setSessionId(parsed.session_id);
        }
      }
    }
    setAttachments([]);
    setStreaming(false);
  }

  async function onAttach(event: ChangeEvent<HTMLInputElement>): Promise<void> {
    const files = event.target.files;
    if (!files) {
      return;
    }
    const entries = await Promise.all(
      Array.from(files).map(async (file) => ({
        name: file.name,
        content: await file.text(),
      })),
    );
    setAttachments(entries);
    notify("info", `${entries.length} attachment(s) loaded.`);
  }

  function exportSession(): void {
    const markdown = messages
      .map((item) => `## ${item.role === "user" ? "User" : "Assistant"}\n\n${item.content}\n`)
      .join("\n");
    const blob = new Blob([markdown], { type: "text/markdown" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `chat-session-${sessionId ?? "new"}.md`;
    link.click();
    URL.revokeObjectURL(url);
    notify("success", "Session exported to markdown.");
  }

  return (
    <PageShell title="AI Chat" subtitle="Streaming markdown chat with code highlighting, session memory, and citations.">
      <div className="chat-layout">
        <div className="inline-form">
          <input multiple type="file" onChange={onAttach} />
          <button type="button" onClick={exportSession}>Export Session</button>
        </div>
        {attachments.length > 0 ? (
          <div className="card">
            <strong>Attachments</strong>
            <p>{attachments.map((item) => item.name).join(", ")}</p>
          </div>
        ) : null}
        <div className="chat-log">
          {messages.map((item, index) => (
            <article className={`msg ${item.role}`} key={`${item.role}-${index}`}>
              <strong>{item.role === "user" ? "You" : "Assistant"}</strong>
              <ReactMarkdown remarkPlugins={[remarkGfm]} rehypePlugins={[rehypeHighlight]}>
                {item.content || "…"}
              </ReactMarkdown>
            </article>
          ))}
        </div>
        <form className="chat-form" onSubmit={onSubmit}>
          <textarea
            value={message}
            onChange={(event) => setMessage(event.target.value)}
            placeholder="Ask for repo analysis, refactor, bug fix, test generation..."
          />
          <button disabled={!canSend} type="submit">
            {streaming ? "Streaming..." : "Send"}
          </button>
        </form>
      </div>
    </PageShell>
  );
}
