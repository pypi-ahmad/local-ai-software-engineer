from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from local_ai_se.api.deps import get_current_user
from local_ai_se.db.models import User
from local_ai_se.gitops.service import GitService

router = APIRouter()
service = GitService()


class RepoPathPayload(BaseModel):
    path: str


class ClonePayload(BaseModel):
    repo_url: str
    destination_path: str


class BranchPayload(RepoPathPayload):
    branch: str
    checkout: bool = False


class RefPayload(RepoPathPayload):
    ref: str


class CommitPayload(RepoPathPayload):
    message: str = Field(min_length=1)


class StashPayload(RepoPathPayload):
    message: str | None = None


class FilePayload(RepoPathPayload):
    file_path: str


class RestorePayload(RepoPathPayload):
    pathspec: str


class TagPayload(RepoPathPayload):
    name: str
    message: str | None = None


@router.post("/clone")
async def clone(payload: ClonePayload, _: User = Depends(get_current_user)) -> dict[str, str]:
    output = await service.clone(payload.repo_url, payload.destination_path)
    return {"output": output}


@router.post("/status")
async def status(payload: RepoPathPayload, _: User = Depends(get_current_user)) -> dict[str, str]:
    return {"status": await service.status(payload.path)}


@router.post("/diff")
async def diff(payload: RepoPathPayload, _: User = Depends(get_current_user)) -> dict[str, str]:
    return {"diff": await service.diff(payload.path)}


@router.post("/history")
async def history(payload: RepoPathPayload, _: User = Depends(get_current_user)) -> dict[str, str]:
    return {"history": await service.history(payload.path)}


@router.post("/branches")
async def branches(payload: RepoPathPayload, _: User = Depends(get_current_user)) -> dict[str, str]:
    return {"branches": await service.branches(payload.path)}


@router.post("/branch")
async def create_branch(payload: BranchPayload, _: User = Depends(get_current_user)) -> dict[str, str]:
    output = await service.create_branch(payload.path, payload.branch, payload.checkout)
    return {"output": output}


@router.post("/checkout")
async def checkout(payload: RefPayload, _: User = Depends(get_current_user)) -> dict[str, str]:
    return {"output": await service.checkout(payload.path, payload.ref)}


@router.post("/commit")
async def commit(payload: CommitPayload, _: User = Depends(get_current_user)) -> dict[str, str]:
    return {"output": await service.commit(payload.path, payload.message)}


@router.post("/merge")
async def merge(payload: RefPayload, _: User = Depends(get_current_user)) -> dict[str, str]:
    return {"output": await service.merge(payload.path, payload.ref)}


@router.post("/rebase")
async def rebase(payload: RefPayload, _: User = Depends(get_current_user)) -> dict[str, str]:
    return {"output": await service.rebase(payload.path, payload.ref)}


@router.post("/stash")
async def stash(payload: StashPayload, _: User = Depends(get_current_user)) -> dict[str, str]:
    return {"output": await service.stash(payload.path, payload.message)}


@router.post("/stash/pop")
async def stash_pop(payload: RepoPathPayload, _: User = Depends(get_current_user)) -> dict[str, str]:
    return {"output": await service.stash_pop(payload.path)}


@router.post("/restore")
async def restore(payload: RestorePayload, _: User = Depends(get_current_user)) -> dict[str, str]:
    return {"output": await service.restore(payload.path, payload.pathspec)}


@router.post("/blame")
async def blame(payload: FilePayload, _: User = Depends(get_current_user)) -> dict[str, str]:
    return {"output": await service.blame(payload.path, payload.file_path)}


@router.post("/tags")
async def tags(payload: RepoPathPayload, _: User = Depends(get_current_user)) -> dict[str, str]:
    return {"output": await service.tags(payload.path)}


@router.post("/tag")
async def create_tag(payload: TagPayload, _: User = Depends(get_current_user)) -> dict[str, str]:
    return {"output": await service.create_tag(payload.path, payload.name, payload.message)}
