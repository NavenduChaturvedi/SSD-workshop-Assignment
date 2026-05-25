# Todos Spec

## Overview
Core todo management. Users can create, list, complete, and delete todos.

## Data Model

### Todo
| Field    | Type   | Values                      |
|----------|--------|-----------------------------|
| id       | int    | auto-incremented, read-only |
| title    | string | 1–200 characters            |
| priority | enum   | low, medium, high           |
| status   | enum   | open, complete              |

## Endpoints

### POST /todos
- Creates a new todo
- Required: title
- Optional: priority (defaults to medium)
- Returns: created todo with status 201

### GET /todos
- Returns list of all todos
- Optional filter: priority (low/medium/high)
- Optional filter: status (open/complete)
- Returns: array of todos

### PATCH /todos/{id}/complete
- Marks a todo as complete
- Returns 404 if todo not found
- Returns: updated todo

### DELETE /todos/{id}
- Deletes a todo
- Returns 404 if todo not found
- Returns: 204 no content

## What we are NOT doing
- No edit/update of title or priority after creation
- No due dates
- No tags or categories
- No pagination