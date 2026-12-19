from typing import Literal

from pydantic import BaseModel, Field, field_validator


class CustomerCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: str = Field(default="", max_length=254)
    company: str = Field(default="", max_length=120)
    role: str = Field(default="", max_length=120)
    status: str = Field(default="Active customer", max_length=60)
    plan: str = Field(default="", max_length=80)
    preferences: list[str] = Field(default_factory=list, max_length=30)

    @field_validator("name")
    @classmethod
    def name_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Customer name cannot be blank.")
        return value


class CustomerUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    email: str | None = Field(default=None, max_length=254)
    company: str | None = Field(default=None, max_length=120)
    role: str | None = Field(default=None, max_length=120)
    status: str | None = Field(default=None, max_length=60)
    plan: str | None = Field(default=None, max_length=80)
    preferences: list[str] | None = Field(default=None, max_length=30)

    @field_validator("name")
    @classmethod
    def update_name_must_not_be_blank(cls, value: str | None) -> str | None:
        if value is not None:
            value = value.strip()
            if not value:
                raise ValueError("Customer name cannot be blank.")
        return value


class CustomerRecord(BaseModel):
    customer_id: str
    name: str
    email: str
    company: str
    role: str
    status: str
    plan: str
    preferences: list[str]
    created_at: str
    updated_at: str


class MemoryCreate(BaseModel):
    customer_id: str = Field(min_length=1, max_length=40)
    category: Literal["Preference", "Interaction", "Topic", "Interest", "Summary"]
    title: str = Field(min_length=1, max_length=120)
    content: str = Field(min_length=1, max_length=2000)

    @field_validator("title", "content")
    @classmethod
    def memory_text_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Memory title and content cannot be blank.")
        return value


class FeedbackCreate(BaseModel):
    customer_id: str = Field(min_length=1, max_length=40)
    rating: int = Field(ge=1, le=5)
    sentiment: Literal["Positive", "Neutral", "Needs attention"]
    comment: str = Field(default="", max_length=2000)


class ResetRequest(BaseModel):
    confirm: bool
