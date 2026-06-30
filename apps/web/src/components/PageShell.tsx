import type { ReactNode } from "react";

export function PageShell(props: { title: string; subtitle: string; children?: ReactNode }) {
  return (
    <section className="page">
      <header>
        <h2>{props.title}</h2>
        <p>{props.subtitle}</p>
      </header>
      {props.children}
    </section>
  );
}
