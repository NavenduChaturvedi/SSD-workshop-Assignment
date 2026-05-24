from enum import Enum
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field


class Priority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class TodoStatus(str, Enum):
    open = "open"
    complete = "complete"


class TodoCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    priority: Priority = Priority.medium


class Todo(BaseModel):
    id: int
    title: str
    priority: Priority
    status: TodoStatus = TodoStatus.open


app = FastAPI(title="Todo REST API")

todos: list[Todo] = []
next_id = 1


def get_todo_index(todo_id: int) -> int:
    for index, todo in enumerate(todos):
        if todo.id == todo_id:
            return index
    raise HTTPException(status_code=404, detail="Todo not found")


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Todo REST API is running"}


@app.post("/todos", response_model=Todo, status_code=201)
def create_todo(payload: TodoCreate) -> Todo:
    global next_id

    todo = Todo(id=next_id, title=payload.title, priority=payload.priority)
    next_id += 1
    todos.append(todo)
    return todo


@app.get("/todos", response_model=list[Todo])
def list_todos(
    priority: Optional[Priority] = Query(default=None),
    status: Optional[TodoStatus] = Query(default=None),
) -> list[Todo]:
    filtered_todos = todos

    if priority is not None:
        filtered_todos = [todo for todo in filtered_todos if todo.priority == priority]

    if status is not None:
        filtered_todos = [todo for todo in filtered_todos if todo.status == status]

    return filtered_todos


@app.patch("/todos/{todo_id}/complete", response_model=Todo)
def complete_todo(todo_id: int) -> Todo:
    index = get_todo_index(todo_id)
    todo = todos[index]
    todo_data = todo.model_dump() if hasattr(todo, "model_dump") else todo.dict()
    updated_todo = Todo(**{**todo_data, "status": TodoStatus.complete})
    todos[index] = updated_todo
    return updated_todo


@app.delete("/todos/{todo_id}", status_code=204)
def delete_todo(todo_id: int) -> None:
    index = get_todo_index(todo_id)
    todos.pop(index)
