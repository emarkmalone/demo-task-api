"""Main FastAPI application for Task Manager."""

from datetime import datetime
from typing import Dict, List
from fastapi import FastAPI, HTTPException, status
from app.models import Task, TaskCreate, TaskUpdate

app = FastAPI(
    title="Task Manager API",
    description="A simple REST API for managing tasks - Claude Code Demo",
    version="1.0.0"
)

# In-memory storage (data is lost when server restarts)
tasks_db: Dict[int, Task] = {}
next_id: int = 1


@app.get("/")
def read_root():
    """Root endpoint with API information."""
    return {
        "message": "Welcome to Task Manager API",
        "docs": "/docs",
        "endpoints": {
            "tasks": "/tasks",
            "create": "POST /tasks",
            "get": "GET /tasks/{task_id}",
            "update": "PUT /tasks/{task_id}",
            "delete": "DELETE /tasks/{task_id}"
        }
    }


@app.get("/tasks", response_model=List[Task])
def get_tasks(completed: bool = None) -> List[Task]:
    """
    Get all tasks, optionally filtered by completion status.

    Args:
        completed: Optional filter for completed/incomplete tasks

    Returns:
        List of tasks
    """
    tasks_list = list(tasks_db.values())

    if completed is not None:
        tasks_list = [task for task in tasks_list if task.completed == completed]

    return tasks_list


@app.post("/tasks", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(task: TaskCreate) -> Task:
    """
    Create a new task.

    Args:
        task: Task data

    Returns:
        Created task with assigned ID
    """
    global next_id

    new_task = Task(
        id=next_id,
        title=task.title,
        description=task.description,
        completed=task.completed,
        created_at=datetime.now()
    )

    tasks_db[next_id] = new_task
    next_id += 1

    return new_task


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int) -> Task:
    """
    Get a specific task by ID.

    Args:
        task_id: Task identifier

    Returns:
        Task details

    Raises:
        HTTPException: 404 if task not found
    """
    if task_id not in tasks_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found"
        )

    return tasks_db[task_id]


@app.put("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, task_update: TaskUpdate) -> Task:
    """
    Update an existing task.

    Args:
        task_id: Task identifier
        task_update: Fields to update

    Returns:
        Updated task

    Raises:
        HTTPException: 404 if task not found
    """
    if task_id not in tasks_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found"
        )

    existing_task = tasks_db[task_id]

    # Update only provided fields
    update_data = task_update.model_dump(exclude_unset=True)
    updated_task = existing_task.model_copy(update=update_data)

    tasks_db[task_id] = updated_task

    return updated_task


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int) -> None:
    """
    Delete a task.

    Args:
        task_id: Task identifier

    Raises:
        HTTPException: 404 if task not found
    """
    if task_id not in tasks_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found"
        )

    del tasks_db[task_id]
