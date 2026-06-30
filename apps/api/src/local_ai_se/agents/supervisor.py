from __future__ import annotations

from typing import Any, TypedDict

from langgraph.graph import END, StateGraph


class AgentState(TypedDict):
    objective: str
    repository_path: str | None
    plan: list[str]
    findings: list[str]
    done: bool


def planner_node(state: AgentState) -> AgentState:
    objective = state["objective"].strip()
    steps = [
        "Analyze repository structure",
        "Search relevant code context",
        "Propose patch/test/doc actions",
        "Execute approved terminal tasks",
        "Summarize outcomes",
    ]
    state["plan"] = [f"Objective: {objective}", *steps]
    return state


def repository_node(state: AgentState) -> AgentState:
    repo = state.get("repository_path") or "(no-repo)"
    state["findings"].append(f"Repository scope: {repo}")
    return state


def code_node(state: AgentState) -> AgentState:
    state["findings"].append("Code agent prepared edit/test suggestions")
    return state


def review_node(state: AgentState) -> AgentState:
    state["findings"].append("Review agent generated risk annotations")
    state["done"] = True
    return state


class SupervisorGraph:
    def __init__(self) -> None:
        workflow = StateGraph(AgentState)
        workflow.add_node("planner", planner_node)
        workflow.add_node("repository", repository_node)
        workflow.add_node("code", code_node)
        workflow.add_node("review", review_node)
        workflow.set_entry_point("planner")
        workflow.add_edge("planner", "repository")
        workflow.add_edge("repository", "code")
        workflow.add_edge("code", "review")
        workflow.add_edge("review", END)
        self.graph = workflow.compile()

    def run(self, objective: str, repository_path: str | None) -> dict[str, Any]:
        initial: AgentState = {
            "objective": objective,
            "repository_path": repository_path,
            "plan": [],
            "findings": [],
            "done": False,
        }
        result = self.graph.invoke(initial)
        return dict(result)
