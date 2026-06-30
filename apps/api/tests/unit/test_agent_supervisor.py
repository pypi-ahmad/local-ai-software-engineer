from local_ai_se.agents.supervisor import SupervisorGraph


def test_supervisor_generates_plan_and_findings() -> None:
    result = SupervisorGraph().run("fix failing tests", "/tmp/repo")
    assert result["done"] is True
    assert any("Objective" in step for step in result["plan"])
    assert any("Repository scope" in finding for finding in result["findings"])
