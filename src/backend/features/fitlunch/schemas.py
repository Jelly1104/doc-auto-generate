from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class Exercise(BaseModel):
    name: str = Field(..., description="운동 동작명")
    duration: int = Field(..., gt=0, description="동작 시간(초)")
    description: str = Field(..., description="설명/가이드")


class Routine(BaseModel):
    id: str = Field(..., description="루틴 ID")
    name: str
    description: Optional[str] = None
    duration: int = Field(..., gt=0, description="루틴 시간(분)")
    exercises: List[Exercise]
    tags: List[str] = Field(default_factory=list)


class HistoryCreate(BaseModel):
    routine_id: str
    start_time: datetime
    end_time: datetime
    calories_burned: Optional[float] = Field(default=None, ge=0)


class History(BaseModel):
    id: str
    user_id: str
    routine_id: str
    start_time: datetime
    end_time: datetime
    calories_burned: Optional[float] = Field(default=None, ge=0)
    created_at: datetime
