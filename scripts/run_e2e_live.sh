#!/usr/bin/env bash
set -euo pipefail

API_BASE=${API_BASE:-http://localhost:18000/api/v1}
WEB_BASE=${WEB_BASE:-http://localhost:15173}
WORKDIR=${WORKDIR:-/tmp/lse-e2e}
ADMIN_EMAIL=${ADMIN_EMAIL:-admin@example.com}
ADMIN_PASSWORD=${ADMIN_PASSWORD:-StrongPass123}
REPOSITORY_NAME=${REPOSITORY_NAME:-local-ai-software-engineer}
REPOSITORY_PATH=${REPOSITORY_PATH:-/app/apps/api}
REQUIRE_MODELS=${REQUIRE_MODELS:-0}

rm -rf "$WORKDIR"
mkdir -p "$WORKDIR"

for _ in $(seq 1 60); do
  if curl -fsS "$API_BASE/health" > "$WORKDIR/health.json"; then
    break
  fi
  sleep 1
done

if [[ ! -s "$WORKDIR/health.json" ]]; then
  echo "Health endpoint did not become ready" >&2
  exit 1
fi

BOOTSTRAP_CODE=$(curl -sS -o "$WORKDIR/bootstrap.json" -w "%{http_code}" -X POST "$API_BASE/auth/bootstrap" \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"$ADMIN_EMAIL\",\"password\":\"$ADMIN_PASSWORD\"}")

if [[ "$BOOTSTRAP_CODE" == "200" ]]; then
  TOKEN=$(python3 - <<PY
import json
print(json.load(open("$WORKDIR/bootstrap.json"))["access_token"])
PY
)
else
  curl -sS -X POST "$API_BASE/auth/login" \
    -H "Content-Type: application/json" \
    -d "{\"email\":\"$ADMIN_EMAIL\",\"password\":\"$ADMIN_PASSWORD\"}" > "$WORKDIR/login.json"
  TOKEN=$(python3 - <<PY
import json
print(json.load(open("$WORKDIR/login.json"))["access_token"])
PY
)
fi

AUTH_HEADER="Authorization: Bearer $TOKEN"

curl -sS -X POST "$API_BASE/repos" -H "$AUTH_HEADER" -H "Content-Type: application/json" \
  -d "{\"name\":\"$REPOSITORY_NAME\",\"path\":\"$REPOSITORY_PATH\"}" > "$WORKDIR/repo_create.json"

REPO_ID=$(python3 - <<PY
import json
print(json.load(open("$WORKDIR/repo_create.json"))["id"])
PY
)

curl -sS -X POST "$API_BASE/repos/$REPO_ID/index" -H "$AUTH_HEADER" > "$WORKDIR/repo_index.json"
curl -sS -X POST "$API_BASE/search" -H "$AUTH_HEADER" -H "Content-Type: application/json" \
  -d "{\"repository_id\":\"$REPO_ID\",\"query\":\"ModelRouter\",\"mode\":\"hybrid\",\"limit\":10}" > "$WORKDIR/search.json"
curl -sS "$API_BASE/architecture/$REPO_ID/summary" -H "$AUTH_HEADER" > "$WORKDIR/arch_summary.json"
curl -sS "$API_BASE/architecture/$REPO_ID/mermaid" -H "$AUTH_HEADER" > "$WORKDIR/arch_mermaid.json"
curl -sS "$API_BASE/architecture/$REPO_ID/dependency-graph" -H "$AUTH_HEADER" > "$WORKDIR/dependency_graph.json"

curl -sS -X POST "$API_BASE/reviews/$REPO_ID" -H "$AUTH_HEADER" > "$WORKDIR/review.json"
curl -sS -X POST "$API_BASE/docs/$REPO_ID" -H "$AUTH_HEADER" > "$WORKDIR/docs.json"
curl -sS -X POST "$API_BASE/tests/$REPO_ID/generate" -H "$AUTH_HEADER" > "$WORKDIR/tests_generate.json"

curl -sS -X POST "$API_BASE/agents/run" -H "$AUTH_HEADER" -H "Content-Type: application/json" \
  -d '{"objective":"Analyze repository and report high-risk areas","repository_path":"/app/apps/api"}' > "$WORKDIR/agent_run.json"

curl -sS -X POST "$API_BASE/terminal/execute" -H "$AUTH_HEADER" -H "Content-Type: application/json" \
  -d '{"cwd":"/app/apps/api","command":"pwd","approved":false,"timeout_seconds":60}' > "$WORKDIR/terminal_readonly.json"

curl -sS -X POST "$API_BASE/terminal/execute" -H "$AUTH_HEADER" -H "Content-Type: application/json" \
  -d '{"cwd":"/app/apps/api","command":"uv sync","approved":false,"timeout_seconds":60}' > "$WORKDIR/terminal_mutating.json"

curl -sS "$API_BASE/observability/runtime" -H "$AUTH_HEADER" > "$WORKDIR/runtime.json"
curl -sS "$API_BASE/observability/timeline" -H "$AUTH_HEADER" > "$WORKDIR/timeline.json"
curl -sS "$WEB_BASE" > "$WORKDIR/web_index.html"

MODELS_CODE=$(curl -sS -o "$WORKDIR/models.json" -w "%{http_code}" "$API_BASE/models")
ROUTE_CODE=$(curl -sS -o "$WORKDIR/model_route_code.json" -w "%{http_code}" "$API_BASE/models/route/code")
CHAT_CODE=$(curl -sS -o "$WORKDIR/chat_init.json" -w "%{http_code}" -X POST "$API_BASE/chat/stream" \
  --max-time 120 \
  -H "$AUTH_HEADER" -H "Content-Type: application/json" \
  -d '{"session_id":null,"message":"Reply exactly: OK","task_type":"chat","attachments":[]}')

python3 - <<PY
import json
import pathlib

work = pathlib.Path("$WORKDIR")
repo_id = json.loads((work / "repo_create.json").read_text())["id"]
index = json.loads((work / "repo_index.json").read_text())
search = json.loads((work / "search.json").read_text())
review = json.loads((work / "review.json").read_text())
docs = json.loads((work / "docs.json").read_text())
tests_out = json.loads((work / "tests_generate.json").read_text())
term_ro = json.loads((work / "terminal_readonly.json").read_text())
term_mut = json.loads((work / "terminal_mutating.json").read_text())
runtime = json.loads((work / "runtime.json").read_text())
html = (work / "web_index.html").read_text()

assert index["repository_id"] == repo_id
assert index["files_indexed"] > 0
assert index["symbols_indexed"] > 0
assert len(search) > 0
assert len(review["issues"]) >= 1
assert len(docs["written"]) >= 2
assert len(tests_out["artifacts"]) >= 1
assert term_ro["return_code"] == 0
assert term_mut["requires_approval"] is True
assert term_mut["approved"] is False
assert "cpu_load_1m" in runtime and "memory_total_kb" in runtime
assert "<title>Local AI Software Engineer</title>" in html

print("E2E_OK")
print(f"repo_id={repo_id}")
print(f"files_indexed={index['files_indexed']}")
print(f"symbols_indexed={index['symbols_indexed']}")
print(f"search_hits={len(search)}")
print(f"review_issues={len(review['issues'])}")
print(f"docs_written={len(docs['written'])}")
print(f"generated_tests={len(tests_out['artifacts'])}")
print(f"terminal_readonly_return={term_ro['return_code']}")
print(f"terminal_mutating_requires_approval={term_mut['requires_approval']}")
PY

echo "MODELS_HTTP=$MODELS_CODE"
echo "ROUTE_HTTP=$ROUTE_CODE"
echo "CHAT_HTTP=$CHAT_CODE"
CHAT_DONE_EVENTS=$(grep -c "^event: done" "$WORKDIR/chat_init.json" || true)
CHAT_ERROR_EVENTS=$(grep -c "^event: error" "$WORKDIR/chat_init.json" || true)
echo "CHAT_DONE_EVENTS=$CHAT_DONE_EVENTS"
echo "CHAT_ERROR_EVENTS=$CHAT_ERROR_EVENTS"

if [[ "$REQUIRE_MODELS" == "1" ]]; then
  if [[ "$MODELS_CODE" != "200" || "$ROUTE_CODE" != "200" || "$CHAT_CODE" != "200" ]]; then
    echo "Model checks failed while REQUIRE_MODELS=1" >&2
    exit 1
  fi
  if [[ "$CHAT_DONE_EVENTS" -lt 1 || "$CHAT_ERROR_EVENTS" -gt 0 ]]; then
    echo "Chat stream validation failed while REQUIRE_MODELS=1" >&2
    exit 1
  fi
fi

ls -la "$WORKDIR"
