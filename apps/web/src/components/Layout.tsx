import { useEffect, useState } from "react";
import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { useTheme } from "../hooks/useTheme";
import type { NotificationMessage } from "../lib/notifications";

const NAV_ITEMS = [
  ["/", "Dashboard"],
  ["/chat", "AI Chat"],
  ["/repos", "Repository Browser"],
  ["/explorer", "Code Explorer"],
  ["/search", "Search"],
  ["/architecture", "Architecture"],
  ["/uml", "UML"],
  ["/deps", "Dependency Graph"],
  ["/prs", "Pull Requests"],
  ["/review", "Code Review"],
  ["/docs", "Documentation"],
  ["/terminal", "Terminal"],
  ["/activity", "Agent Activity"],
  ["/memory", "Memory"],
  ["/settings", "Settings"],
  ["/models", "Model Manager"],
  ["/logs", "Logs"],
] as const;

export function Layout() {
  const { dark, toggle } = useTheme();
  const navigate = useNavigate();
  const [notifications, setNotifications] = useState<NotificationMessage[]>([]);

  useEffect(() => {
    function onNotify(event: Event): void {
      const custom = event as CustomEvent<NotificationMessage>;
      const message = custom.detail;
      setNotifications((prev) => [...prev, message]);
      window.setTimeout(() => {
        setNotifications((prev) => prev.filter((item) => item.id !== message.id));
      }, 4500);
    }

    function onKeyDown(event: KeyboardEvent): void {
      if (event.ctrlKey && event.key.toLowerCase() === "k") {
        event.preventDefault();
        navigate("/search");
      }
      if (event.ctrlKey && event.shiftKey && event.key.toLowerCase() === "c") {
        event.preventDefault();
        navigate("/chat");
      }
    }

    window.addEventListener("lse:notify", onNotify as EventListener);
    window.addEventListener("keydown", onKeyDown);
    return () => {
      window.removeEventListener("lse:notify", onNotify as EventListener);
      window.removeEventListener("keydown", onKeyDown);
    };
  }, [navigate]);

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <h1>Local AI SE</h1>
        <nav>
          {NAV_ITEMS.map(([path, label]) => (
            <NavLink key={path} to={path} className={({ isActive }) => (isActive ? "active" : "")}> 
              {label}
            </NavLink>
          ))}
        </nav>
        <button className="theme-btn" onClick={toggle} type="button">
          {dark ? "Switch Light" : "Switch Dark"}
        </button>
      </aside>
      <main className="content">
        <div className="notification-stack">
          {notifications.map((item) => (
            <article className={`notification ${item.level}`} key={item.id}>
              {item.text}
            </article>
          ))}
        </div>
        <Outlet />
      </main>
    </div>
  );
}
