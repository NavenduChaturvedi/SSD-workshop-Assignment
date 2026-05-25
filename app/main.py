import os
from enum import Enum
from typing import Optional, List

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query, Depends, Response
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

load_dotenv()
from . import models, schemas
from .database import engine, Base, get_db

Base.metadata.create_all(bind=engine)


app = FastAPI(title="Todo REST API")

# serve frontend
if os.path.isdir("frontend"):
    app.mount("/static", StaticFiles(directory="frontend"), name="static")


@app.get("/")
def index():
    index_path = os.path.join("frontend", "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path, media_type="text/html")
    return {"status": "ok"}


# db-backed endpoints below


@app.post("/todos", response_model=schemas.TodoResponse, status_code=201)
def create_todo(payload: schemas.TodoCreate, db: Session = Depends(get_db)):
    todo = models.Todo(title=payload.title, priority=payload.priority)
    db.add(todo)
    db.commit()
    db.refresh(todo)
    return todo


@app.get("/todos", response_model=List[schemas.TodoResponse])
def list_todos(
    priority: Optional[str] = Query(default=None),
    status: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
    page: int = Query(default=1, ge=1),
    per_page: int = Query(default=20, ge=1, le=100),
    sort_by: Optional[str] = Query(default="id"),
    order: Optional[str] = Query(default="asc"),
) -> List[schemas.TodoResponse]:
    q = db.query(models.Todo)
    if priority:
        q = q.filter(models.Todo.priority == priority)
    if status:
        q = q.filter(models.Todo.status == status)

    # sorting
    valid_sort = {"id": models.Todo.id, "title": models.Todo.title, "priority": models.Todo.priority, "status": models.Todo.status}
    sort_col = valid_sort.get(sort_by, models.Todo.id)
    if order == "desc":
        q = q.order_by(sort_col.desc())
    else:
        q = q.order_by(sort_col.asc())

    total = q.count()
    items = q.offset((page - 1) * per_page).limit(per_page).all()
    # include total in response header
    # FastAPI returns headers via Response parameter
    # set header on Response
    try:
        Response.headers["X-Total-Count"] = str(total)
    except Exception:
        pass
    return items


@app.patch("/todos/{todo_id}", response_model=schemas.TodoResponse)
def update_todo(todo_id: int, payload: schemas.TodoUpdate, db: Session = Depends(get_db)):
    todo = db.query(models.Todo).filter(models.Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    if payload.title is not None:
        todo.title = payload.title
    if payload.priority is not None:
        todo.priority = payload.priority
    db.add(todo)
    db.commit()
    db.refresh(todo)
    return todo


@app.patch("/todos/{todo_id}/complete", response_model=schemas.TodoResponse)
def complete_todo(todo_id: int, db: Session = Depends(get_db)):
    todo = db.query(models.Todo).filter(models.Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    todo.status = models.StatusEnum.complete.value
    db.add(todo)
    db.commit()
    db.refresh(todo)
    return todo


@app.delete("/todos/{todo_id}", status_code=204)
def delete_todo(todo_id: int, db: Session = Depends(get_db)) -> None:
    todo = db.query(models.Todo).filter(models.Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    db.delete(todo)
    db.commit()
    return None
