from pydantic import BaseModel, Field
from pydantic.functional_validators import field_validator
from datetime import datetime
from typing import Optional
from enum import Enum

class PriorityEnum(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    urgent = "urgent"

class TokenData(BaseModel):
    username: str = None

class UserCreate(BaseModel):
    username: str
    password: str

class UserOut(BaseModel):
    id: str
    username: str

class TaskCreate(BaseModel):
    name: str = Field(..., min_length=2)
    details: Optional[str] = None
    priority: PriorityEnum = PriorityEnum.medium

    @field_validator('name')
    def validate_name(cls, v):
        if any(c.isdigit() for c in v):
            raise ValueError('Название не должно содержать цифры')
        return v.strip()

class TaskUpdate(BaseModel):
    name: Optional[str] = None
    details: Optional[str] = None
    priority: Optional[PriorityEnum] = None

    @field_validator('name')
    def validate_update_name(cls, v):
        if v is not None:
            if any(c.isdigit() for c in v):
                raise ValueError('Название не должно содержать цифры')
            return v.strip()
        return v

class CommentCreate(BaseModel):
    text: str = Field(..., min_length=1)

class CommentOut(BaseModel):
    id: str
    text: str
    task_id: str
    author_id: str
    created_at: datetime

class TaskOut(BaseModel):
    id: str
    name: str
    details: Optional[str] = None
    priority: PriorityEnum
    owner_id: str
    created_date: datetime
    modified_date: datetime
    comments: list[CommentOut] = []