from __future__ import annotations

import asyncio
import uuid
from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession

from local_ai_se.db.models import TerminalCommand, TerminalSession
from local_ai_se.terminal.policy import CommandPolicy


class TerminalService:
    def __init__(self) -> None:
        self.policy = CommandPolicy()

    async def execute(
        self,
        session: AsyncSession,
        cwd: str,
        command: str,
        timeout_seconds: int,
        approved: bool,
        session_id: uuid.UUID | None,
    ) -> TerminalCommand:
        decision = self.policy.classify(command)

        terminal_session: TerminalSession
        if session_id is None:
            terminal_session = TerminalSession(cwd=cwd, created_by="local-user")
            session.add(terminal_session)
            await session.flush()
        else:
            existing_session = await session.get(TerminalSession, session_id)
            if existing_session is None:
                raise ValueError("Terminal session not found")
            terminal_session = existing_session

        command_row = TerminalCommand(
            session_id=terminal_session.id,
            command=command,
            requires_approval=decision.requires_approval,
            approved=approved if decision.requires_approval else True,
        )
        session.add(command_row)
        await session.flush()

        if decision.requires_approval and not approved:
            await session.commit()
            return command_row

        safe_cwd = Path(cwd).resolve()
        proc = await asyncio.create_subprocess_shell(
            command,
            cwd=str(safe_cwd),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        try:
            stdout_bytes, stderr_bytes = await asyncio.wait_for(proc.communicate(), timeout_seconds)
        except TimeoutError:
            proc.kill()
            stdout_bytes, stderr_bytes = await proc.communicate()
            command_row.return_code = 124
            command_row.stdout = stdout_bytes.decode("utf-8", errors="replace")
            command_row.stderr = "command timed out"
            await session.commit()
            return command_row

        command_row.return_code = proc.returncode
        command_row.stdout = stdout_bytes.decode("utf-8", errors="replace")
        command_row.stderr = stderr_bytes.decode("utf-8", errors="replace")
        await session.commit()
        return command_row
