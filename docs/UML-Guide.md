# UML Guide

## Current Implementation

- Mermaid graph export endpoint:
  - `GET /api/v1/architecture/{repository_id}/mermaid`

## Generated Content

- Repository -> file edges.
- File -> symbol edges.

## Export Strategy

- Mermaid source generated server-side.
- Frontend can render Mermaid and export SVG/PNG using client renderer.

## Design Decision

Mermaid-first export keeps output text-diffable, Git-friendly, and low-overhead.
