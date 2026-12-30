from monitoring.metrics import record_rag_metrics
from security.guardrails import validate_input
import time
import uuid
import threading

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException

from api.auth import get_current_user

from api.schemas import (
    ChatRequest,
    ChatResponse,
    MemoryRequest,
    SaveMemoryRequest
)

from agent.dual_memory import run_dual_memory_agent

from memory.short_term import (
    client,
    session_key,
    get_history,
    clear_history,
    get_session_ttl
)

from memory.long_term import (
    get_memories,
    delete_memories
)

from memory.manager import (
    prepare_summary,
    remember_summary
)


router = APIRouter(prefix="/api/v1")

# Limit simultaneous model execution on m6i.xlarge
inference_lock = threading.Lock()


@router.post("/session")
def create_session(
    user=Depends(get_current_user)
):

    return {
        "session_id": str(uuid.uuid4()),
        "message": "Session created"
    }


@router.post("/chat", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    user=Depends(get_current_user)
):

    if not inference_lock.acquire(blocking=False):

        raise HTTPException(
            status_code=503,
            detail="Model busy. Please retry.",
            headers={"Retry-After": "5"}
        )

    try:

        start = time.perf_counter()

        result = run_dual_memory_agent(
            query=validate_input(request.query),
            user_id=user["user_id"],
            session_id=str(request.session_id),
            access_group=user["access_group"],
            resume=request.resume
        )

        record_rag_metrics(result, time.perf_counter() - start)

        return {
            "session_id": request.session_id,
            "answer": result["answer"],
            "status": result["status"],
            "sources": result.get("sources", []),
            "memory_used": result.get(
                "long_term_memory_used", False
            ),
            "retry_count": result.get("retry_count", 0),
            "latency": round(
                time.perf_counter() - start, 3
            )
        }

    finally:
        inference_lock.release()


@router.get("/history/{session_id}")
def read_history(
    session_id: UUID,
    user=Depends(get_current_user)
):

    args = (
        user["user_id"],
        str(session_id),
        user["access_group"]
    )

    return {
        "session_id": session_id,
        "history": get_history(*args),
        "ttl": get_session_ttl(*args)
    }


@router.delete("/history/{session_id}")
def remove_history(
    session_id: UUID,
    user=Depends(get_current_user)
):

    deleted = clear_history(
        user["user_id"],
        str(session_id),
        user["access_group"]
    )

    return {
        "deleted": bool(deleted)
    }


@router.get("/memory")
def read_memory(
    user=Depends(get_current_user)
):

    memories = get_memories(
        user["user_id"],
        user["access_group"]
    )

    return {
        "memories": memories
    }


@router.post("/memory/preview")
def preview_memory(
    request: MemoryRequest,
    user=Depends(get_current_user)
):

    if not inference_lock.acquire(blocking=False):
        raise HTTPException(
            status_code=503,
            detail="Model busy. Please retry."
        )

    try:

        args = (
            user["user_id"],
            str(request.session_id),
            user["access_group"]
        )

        summary = prepare_summary(*args)

        if not summary:
            raise HTTPException(
                status_code=400,
                detail="No useful issue to remember"
            )

        preview_id = str(uuid.uuid4())

        key = f"{session_key(*args)}:preview:{preview_id}"

        client.setex(key, 300, summary)

        return {
            "preview_id": preview_id,
            "summary": summary,
            "expires_in": 300
        }

    finally:
        inference_lock.release()


@router.post("/memory/save")
def save_approved_memory(
    request: SaveMemoryRequest,
    user=Depends(get_current_user)
):

    args = (
        user["user_id"],
        str(request.session_id),
        user["access_group"]
    )

    key = (
        f"{session_key(*args)}:"
        f"preview:{request.preview_id}"
    )

    summary = client.getdel(key)

    if not summary:
        raise HTTPException(
            status_code=404,
            detail="Preview expired or already used"
        )

    memory_id = remember_summary(
        *args,
        summary
    )

    return {
        "memory_id": memory_id,
        "message": "Memory saved"
    }


@router.delete("/memory")
def remove_memories(
    user=Depends(get_current_user)
):

    count = delete_memories(
        user["user_id"],
        user["access_group"]
    )

    return {
        "deleted_memories": count
    }
