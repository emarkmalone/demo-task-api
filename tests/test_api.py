"""Tests for the Task Manager API."""

import pytest
from fastapi.testclient import TestClient
from app.main import app, tasks_db, next_id

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_db():
    """Reset the database before each test."""
    tasks_db.clear()
    # Reset the next_id counter
    import app.main
    app.main.next_id = 1
    yield
    tasks_db.clear()


def test_read_root():
    """Test the root endpoint returns API information."""
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()
    assert "Task Manager API" in response.json()["message"]


def test_create_task():
    """Test creating a new task."""
    task_data = {
        "title": "Test Task",
        "description": "This is a test task",
        "completed": False
    }

    response = client.post("/tasks", json=task_data)

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == task_data["title"]
    assert data["description"] == task_data["description"]
    assert data["completed"] == task_data["completed"]
    assert "id" in data
    assert "created_at" in data


def test_create_task_title_too_long():
    """Test that creating a task with a title that's too long fails."""
    task_data = {
        "title": "x" * 101,  # Exceeds max_length of 100
        "description": "Test"
    }

    response = client.post("/tasks", json=task_data)
    assert response.status_code == 422


def test_get_all_tasks():
    """Test getting all tasks."""
    # Create some tasks first
    client.post("/tasks", json={"title": "Task 1", "completed": False})
    client.post("/tasks", json={"title": "Task 2", "completed": True})

    response = client.get("/tasks")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["title"] == "Task 1"
    assert data[1]["title"] == "Task 2"


def test_get_tasks_filtered_by_completed():
    """Test filtering tasks by completion status."""
    client.post("/tasks", json={"title": "Task 1", "completed": False})
    client.post("/tasks", json={"title": "Task 2", "completed": True})
    client.post("/tasks", json={"title": "Task 3", "completed": False})

    # Get only completed tasks
    response = client.get("/tasks?completed=true")
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "Task 2"

    # Get only incomplete tasks
    response = client.get("/tasks?completed=false")
    data = response.json()
    assert len(data) == 2


def test_get_single_task():
    """Test getting a specific task by ID."""
    # Create a task
    create_response = client.post("/tasks", json={"title": "Test Task"})
    task_id = create_response.json()["id"]

    # Get the task
    response = client.get(f"/tasks/{task_id}")

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == task_id
    assert data["title"] == "Test Task"


def test_get_nonexistent_task():
    """Test that getting a nonexistent task returns 404."""
    response = client.get("/tasks/999")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_update_task():
    """Test updating a task."""
    # Create a task
    create_response = client.post("/tasks", json={"title": "Original Title"})
    task_id = create_response.json()["id"]

    # Update the task
    update_data = {"title": "Updated Title", "completed": True}
    response = client.put(f"/tasks/{task_id}", json=update_data)

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Title"
    assert data["completed"] is True


def test_update_partial_task():
    """Test partially updating a task."""
    # Create a task
    create_response = client.post("/tasks", json={
        "title": "Original",
        "description": "Original description"
    })
    task_id = create_response.json()["id"]

    # Update only the completed status
    response = client.put(f"/tasks/{task_id}", json={"completed": True})

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Original"  # Unchanged
    assert data["description"] == "Original description"  # Unchanged
    assert data["completed"] is True  # Changed


def test_update_nonexistent_task():
    """Test that updating a nonexistent task returns 404."""
    response = client.put("/tasks/999", json={"title": "Updated"})
    assert response.status_code == 404


def test_delete_task():
    """Test deleting a task."""
    # Create a task
    create_response = client.post("/tasks", json={"title": "To Delete"})
    task_id = create_response.json()["id"]

    # Delete the task
    response = client.delete(f"/tasks/{task_id}")
    assert response.status_code == 204

    # Verify it's gone
    get_response = client.get(f"/tasks/{task_id}")
    assert get_response.status_code == 404


def test_delete_nonexistent_task():
    """Test that deleting a nonexistent task returns 404."""
    response = client.delete("/tasks/999")
    assert response.status_code == 404
