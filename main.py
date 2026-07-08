from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware
from pydantic import BaseModel, Field
from typing import Optional
from dotenv import load_dotenv
import os
import uuid

# ----------------------------
# Load Environment Variables
# ----------------------------
load_dotenv()

API_TOKEN = os.getenv("API_TOKEN")
SESSION_SECRET = os.getenv("SESSION_SECRET")

app = FastAPI()

# ----------------------------
# Session Middleware
# ----------------------------
app.add_middleware(
    SessionMiddleware,
    secret_key=SESSION_SECRET
)

# ----------------------------
# CORS Middleware
# ----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

tasks = []

# ----------------------------
# Authentication
# ----------------------------
security = HTTPBearer()


def verify_token(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    token = credentials.credentials

    if token != API_TOKEN:
        raise HTTPException(
            status_code=401,
            detail="Invalid token"
        )

    # Create Session
    request.session["authenticated"] = True

    return True


# ----------------------------
# Task Model
# ----------------------------
class Task(BaseModel):
    title: str = Field(..., min_length=3)
    description: Optional[str] = None
    completed: bool = False


# ----------------------------
# Home
# ----------------------------
@app.get("/")
def home():
    return {"message": "Task Manager API Running"}


# ----------------------------
# Session
# ----------------------------
@app.get("/session")
def get_session(request: Request):

    if not request.session.get("authenticated"):
        raise HTTPException(
            status_code=401,
            detail="No active session"
        )

    return {
        "authenticated": True
    }


# ----------------------------
# Logout
# ----------------------------
@app.post("/logout")
def logout(request: Request):

    request.session.clear()

    return {
        "message": "Logged out successfully"
    }


# ----------------------------
# Get All Tasks
# ----------------------------
@app.get("/tasks")
def get_tasks(auth: bool = Depends(verify_token)):
    return tasks


# ----------------------------
# Get Task By ID
# ----------------------------
@app.get("/tasks/{task_id}")
def get_task(
    task_id: str,
    auth: bool = Depends(verify_token)
):

    for task in tasks:
        if task["id"] == task_id:
            return task

    raise HTTPException(
        status_code=404,
        detail="Task not found"
    )


# ----------------------------
# Create Task
# ----------------------------
@app.post("/tasks")
def create_task(
    task: Task,
    auth: bool = Depends(verify_token)
):

    new_task = {
        "id": str(uuid.uuid4()),
        "title": task.title,
        "description": task.description,
        "completed": task.completed
    }

    tasks.append(new_task)

    return {
        "message": "Task added successfully",
        "task": new_task
    }


# ----------------------------
# Update Task
# ----------------------------
@app.put("/tasks/{task_id}")
def update_task(
    task_id: str,
    updated_task: Task,
    auth: bool = Depends(verify_token)
):

    for task in tasks:

        if task["id"] == task_id:

            task["title"] = updated_task.title
            task["description"] = updated_task.description
            task["completed"] = updated_task.completed

            return {
                "message": "Task updated successfully",
                "task": task
            }

    raise HTTPException(
        status_code=404,
        detail="Task not found"
    )


# ----------------------------
# Delete Task
# ----------------------------
@app.delete("/tasks/{task_id}")
def delete_task(
    task_id: str,
    auth: bool = Depends(verify_token)
):

    for task in tasks:

        if task["id"] == task_id:

            tasks.remove(task)

            return {
                "message": "Task deleted successfully"
            }

    raise HTTPException(
        status_code=404,
        detail="Task not found"
    )