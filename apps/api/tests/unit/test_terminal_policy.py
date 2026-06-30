from local_ai_se.terminal.policy import CommandPolicy


def test_read_only_command_is_auto_approved() -> None:
    decision = CommandPolicy().classify("rg todo src")
    assert decision.requires_approval is False
    assert decision.reason == "read_only_allowlist"


def test_mutating_command_requires_approval() -> None:
    decision = CommandPolicy().classify("uv sync")
    assert decision.requires_approval is True
    assert decision.reason == "mutating_command"
