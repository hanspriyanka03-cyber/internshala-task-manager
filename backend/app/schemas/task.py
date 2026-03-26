from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import datetime
from uuid import UUID


class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    status: Optional[str] = "pending"
    priority: Optional[str] = "medium"

    @field_validator("title")
    @classmethod
    def title_valid(cls, v):
        if not v or len(v.strip()) == 0:
            raise ValueError("Title cannot be empty")
        if len(v) > 200:
            raise ValueError("Title must be at most 200 characters")
        return v

    @field_validator("status")
    @classmethod
    def status_valid(cls, v):
        if v and v not in ("pending", "in-progress", "completed"):
            raise ValueError("Status must be pending, in-progress, or completed")
        return v

    @field_validator("priority")
    @classmethod
    def priority_valid(cls, v):
        if v and v not in ("low", "medium", "high"):
            raise ValueError("Priority must be low, medium, or high")
        return v


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None

    @field_validator("title")
    @classmethod
    def title_valid(cls, v):
        if v is not None and len(v.strip()) == 0:
            raise ValueError("Title cannot be empty")
        return v

    @field_validator("status")
    @classmethod
    def status_valid(cls, v):
        if v and v not in ("pending", "in-progress", "completed"):
            raise ValueError("Invalid status")
        return v

    @field_validator("priority")
    @classmethod
    def priority_valid(cls, v):
        if v and v not in ("low", "medium", "high"):
            raise ValueError("Invalid priority")
        return v


class TaskResponse(BaseModel):
    id: UUID
    title: str
    description: Optional[str]
    status: str
    priority: str
    user_id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
