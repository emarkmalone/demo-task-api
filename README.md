# Task Manager API - Demo Project

A simple REST API for managing tasks, built to demonstrate Claude Code workflows.

## Features
- Create, read, update, and delete tasks
- RESTful API design
- Input validation
- Unit tests
- Easy to deploy

## Tech Stack
- Python 3.9+
- FastAPI
- Pydantic for validation
- Pytest for testing

## Installation

```bash
pip install -r requirements.txt
```

## Running the API

```bash
uvicorn app.main:app --reload
```

Visit http://localhost:8000/docs for interactive API documentation.

## Running Tests

```bash
pytest tests/ -v
```

## API Endpoints

- `GET /tasks` - List all tasks
- `POST /tasks` - Create a new task
- `GET /tasks/{task_id}` - Get a specific task
- `PUT /tasks/{task_id}` - Update a task
- `DELETE /tasks/{task_id}` - Delete a task

## Project Structure

```
demo-task-api/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI application
│   └── models.py        # Data models
├── tests/
│   ├── __init__.py
│   └── test_api.py      # API tests
├── requirements.txt
├── CLAUDE.md            # Instructions for Claude Code
└── README.md
```

## Learning Objectives

This demo shows:
1. How to structure a Python API project
2. Writing clean, testable code
3. Using Claude Code to iterate and improve
4. Git workflow with Claude
5. Testing and validation
