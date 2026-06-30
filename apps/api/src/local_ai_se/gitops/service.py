from __future__ import annotations

import asyncio
from pathlib import Path


class GitService:
    async def run(self, repo_path: str, *args: str) -> str:
        root = Path(repo_path).expanduser().resolve()
        if not (root / ".git").exists():
            raise ValueError("Not a git repository")
        proc = await asyncio.create_subprocess_exec(
            "git",
            *args,
            cwd=str(root),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await proc.communicate()
        if proc.returncode != 0:
            raise RuntimeError(stderr.decode("utf-8", errors="replace"))
        return stdout.decode("utf-8", errors="replace")

    async def status(self, repo_path: str) -> str:
        return await self.run(repo_path, "status", "--short", "--branch")

    async def diff(self, repo_path: str, target: str | None = None) -> str:
        args = ["diff"]
        if target:
            args.append(target)
        return await self.run(repo_path, *args)

    async def history(self, repo_path: str, limit: int = 20) -> str:
        return await self.run(repo_path, "log", f"--max-count={limit}", "--oneline", "--decorate")

    async def clone(self, repo_url: str, destination_path: str) -> str:
        destination = Path(destination_path).expanduser().resolve()
        destination.parent.mkdir(parents=True, exist_ok=True)
        proc = await asyncio.create_subprocess_exec(
            "git",
            "clone",
            repo_url,
            str(destination),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await proc.communicate()
        if proc.returncode != 0:
            raise RuntimeError(stderr.decode("utf-8", errors="replace"))
        return stdout.decode("utf-8", errors="replace")

    async def branches(self, repo_path: str) -> str:
        return await self.run(repo_path, "branch", "-a")

    async def create_branch(self, repo_path: str, branch: str, checkout: bool) -> str:
        await self.run(repo_path, "branch", branch)
        if checkout:
            return await self.run(repo_path, "checkout", branch)
        return f"Branch created: {branch}"

    async def checkout(self, repo_path: str, ref: str) -> str:
        return await self.run(repo_path, "checkout", ref)

    async def commit(self, repo_path: str, message: str) -> str:
        await self.run(repo_path, "add", "-A")
        return await self.run(repo_path, "commit", "-m", message)

    async def merge(self, repo_path: str, branch: str) -> str:
        return await self.run(repo_path, "merge", branch)

    async def rebase(self, repo_path: str, branch: str) -> str:
        return await self.run(repo_path, "rebase", branch)

    async def stash(self, repo_path: str, message: str | None = None) -> str:
        if message:
            return await self.run(repo_path, "stash", "push", "-m", message)
        return await self.run(repo_path, "stash")

    async def stash_pop(self, repo_path: str) -> str:
        return await self.run(repo_path, "stash", "pop")

    async def restore(self, repo_path: str, pathspec: str) -> str:
        return await self.run(repo_path, "restore", pathspec)

    async def blame(self, repo_path: str, file_path: str) -> str:
        return await self.run(repo_path, "blame", file_path)

    async def tags(self, repo_path: str) -> str:
        return await self.run(repo_path, "tag", "--list")

    async def create_tag(self, repo_path: str, name: str, message: str | None = None) -> str:
        if message:
            return await self.run(repo_path, "tag", "-a", name, "-m", message)
        return await self.run(repo_path, "tag", name)
