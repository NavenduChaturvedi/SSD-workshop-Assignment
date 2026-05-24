# Todo REST API

A simple FastAPI service that stores todos in memory.

## Run

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

## Endpoints

- `POST /todos` with `title` and optional `priority` (`low`, `medium`, `high`)
- `GET /todos` with optional `priority` and `status` filters
- `PATCH /todos/{todo_id}/complete` to mark a todo complete
- `DELETE /todos/{todo_id}` to delete a todo
