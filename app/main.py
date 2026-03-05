from fastapi import FastAPI, Depends
from typing import List
from .models import Task, TaskCreate
from .repositories import SqlTaskRepository
from .database import get_db, engine, Base
from sqlalchemy.orm import Session
from .services import TaskService


app = FastAPI()

@app.on_event("startup")
def startup():
    # ensure the SQLite database and tables exist before handling requests
    Base.metadata.create_all(bind=engine)

# note: old in-memory repo retained for reference but not used
# Singleton Repository Instance
# task_repo = InMemoryTaskRepository()
def get_task_service(db: Session = Depends(get_db)):
    repo = SqlTaskRepository(db)
    return TaskService(repo)
# Dependency Provider
# def get_task_service():
#     return TaskService(task_repo)

@app.get("/tasks", response_model=List[Task])
def read_tasks(service: TaskService = Depends(get_task_service)):
    return service.get_tasks()

@app.post("/tasks", response_model=Task)
def create_task(
    task: TaskCreate, 
    service: TaskService = Depends(get_task_service)
):
    return service.create_task(task)