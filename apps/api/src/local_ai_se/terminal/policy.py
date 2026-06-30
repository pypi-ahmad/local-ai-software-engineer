from __future__ import annotations

import shlex
from dataclasses import dataclass

READ_ONLY_PREFIXES = {
    "cat",
    "ls",
    "pwd",
    "head",
    "tail",
    "sed",
    "awk",
    "grep",
    "rg",
    "find",
    "git status",
    "git log",
    "git diff",
}

MUTATING_TOKENS = {"rm", "mv", "cp", "chmod", "chown", "apt", "dnf", "brew", "pip", "uv", "npm", "pnpm"}
NETWORK_TOKENS = {"curl", "wget", "ssh", "scp", "rsync", "git clone", "git pull", "git push"}


@dataclass(slots=True)
class PolicyDecision:
    requires_approval: bool
    reason: str


class CommandPolicy:
    def classify(self, command: str) -> PolicyDecision:
        normalized = " ".join(command.strip().split())
        if not normalized:
            return PolicyDecision(True, "empty_command")

        if any(token in normalized for token in [">", "|", "&&", ";", "sudo"]):
            return PolicyDecision(True, "compound_or_privileged")

        tokens = shlex.split(normalized)
        head = tokens[0]
        duo = " ".join(tokens[:2]) if len(tokens) >= 2 else head

        if duo in READ_ONLY_PREFIXES or head in READ_ONLY_PREFIXES:
            return PolicyDecision(False, "read_only_allowlist")

        if duo in NETWORK_TOKENS or head in NETWORK_TOKENS:
            return PolicyDecision(True, "network_command")

        if head in MUTATING_TOKENS:
            return PolicyDecision(True, "mutating_command")

        return PolicyDecision(True, "unknown_command")
