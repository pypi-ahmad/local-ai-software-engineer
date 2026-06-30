export interface NotificationMessage {
  id: string;
  level: "info" | "success" | "error";
  text: string;
}

export function notify(level: NotificationMessage["level"], text: string): void {
  const message: NotificationMessage = {
    id: `${Date.now()}-${Math.random().toString(16).slice(2)}`,
    level,
    text,
  };
  window.dispatchEvent(new CustomEvent<NotificationMessage>("lse:notify", { detail: message }));
}
