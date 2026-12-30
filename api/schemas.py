from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict


class ChatRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    session_id: UUID

    query: str = Field(
        min_length=1,
        max_length=2000
    )

    resume: bool = False


class Source(BaseModel):

    citation: str
    source: str


class ChatResponse(BaseModel):

    session_id: UUID
    answer: str
    status: str
    sources: list[Source]
    memory_used: bool
    retry_count: int
    latency: float


class MemoryRequest(BaseModel):

    session_id: UUID


class SaveMemoryRequest(BaseModel):

    session_id: UUID
    preview_id: UUID
