from typing import Literal

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    customer_id: str = Field(min_length=1, max_length=40)
    message: str = Field(min_length=1, max_length=4000)
    allow_grok: bool = True


class ChatResponse(BaseModel):
    customer_id: str
    exchange_id: str
    response: str
    provider: Literal["grok", "demo"]
    warning: str | None = None
    relevant_memories: list[dict]
    relevant_documents: list[dict]
    message: dict
