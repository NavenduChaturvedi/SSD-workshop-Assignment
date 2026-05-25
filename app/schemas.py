from pydantic import BaseModel, Field
from typing import Optional


class TodoCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    priority: Optional[str] = "medium"


class TodoResponse(BaseModel):
    id: int
    title: str
    priority: str
    status: str

    class Config:
        orm_mode = True


class TodoUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    priority: Optional[str] = None

