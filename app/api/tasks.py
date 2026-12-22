from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.core.database import get_db
from app.models.task import Task, TaskStatus, TaskType
from pydantic import BaseModel


router = APIRouter()


class TaskCreate(BaseModel):
    type: TaskType
    input: dict = {}
    dependencies: list = []


class TaskUpdate(BaseModel):
    status: Optional[TaskStatus] = None
    output: Optional[dict] = None
    error_message: Optional[str] = None
    current_agent: Optional[str] = None


class TaskResponse(BaseModel):
    id: int
    type: TaskType
    status: TaskStatus
    input: dict
    output: Optional[dict]
    dependencies: list
    current_agent: Optional[str]
    error_message: Optional[str]
    retry_count: int
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


@router.post("", response_model=TaskResponse, status_code=201)
def create_task(task: TaskCreate, db: Session = Depends(get_db)):
    db_task = Task(type=task.type, input=task.input, dependencies=task.dependencies)
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


@router.get("", response_model=List[TaskResponse])
def list_tasks(
    status: Optional[TaskStatus] = Query(None),
    type: Optional[TaskType] = Query(None),
    limit: int = Query(50, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    query = select(Task)
    if status:
        query = query.where(Task.status == status)
    if type:
        query = query.where(Task.type == type)
    query = query.order_by(Task.created_at.desc()).limit(limit).offset(offset)
    return db.execute(query).scalars().all()


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(task_id: int, db: Session = Depends(get_db)):
    task = db.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.patch("/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, task_update: TaskUpdate, db: Session = Depends(get_db)):
    task = db.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    for field, value in task_update.model_dump(exclude_unset=True).items():
        setattr(task, field, value)
    db.commit()
    db.refresh(task)
    return task