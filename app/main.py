from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.responses import JSONResponse
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager
from typing import List

from app.database import init_db, get_session
from app.models import Task
from app.schemas import TaskCreate, TaskResponse, TaskUpdate
from app.services import generate_ai_summary

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield

app = FastAPI(title="Smart Task Manager API", lifespan=lifespan)

# Global Exception Handler 
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"message": "Internal Server Error", "details": str(exc)},
    )

# 1. POST: Create Task (Triggers External API) 
@app.post("/tasks/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(task_in: TaskCreate, session: AsyncSession = Depends(get_session)):
    # External API Integration
    summary = await generate_ai_summary(task_in.description)
    
    new_task = Task(
        title=task_in.title,
        description=task_in.description,
        ai_summary=summary
    )
    session.add(new_task)
    await session.commit()
    await session.refresh(new_task)
    return new_task

# 2. GET: List Tasks
@app.get("/tasks/", response_model=List[TaskResponse])
async def read_tasks(skip: int = 0, limit: int = 10, session: AsyncSession = Depends(get_session)):
    statement = select(Task).offset(skip).limit(limit)
    result = await session.execute(statement)
    return result.scalars().all()

# 3. PUT: Update Task
@app.put("/tasks/{task_id}", response_model=TaskResponse)
async def update_task(task_id: int, task_in: TaskUpdate, session: AsyncSession = Depends(get_session)):
    statement = select(Task).where(Task.id == task_id)
    result = await session.execute(statement)
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task_data = task_in.model_dump(exclude_unset=True)
    for key, value in task_data.items():
        setattr(task, key, value)
        
    session.add(task)
    await session.commit()
    await session.refresh(task)
    return task

# 4. DELETE: Delete Task
@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(task_id: int, session: AsyncSession = Depends(get_session)):
    statement = select(Task).where(Task.id == task_id)
    result = await session.execute(statement)
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
        
    await session.delete(task)
    await session.commit()
    return None