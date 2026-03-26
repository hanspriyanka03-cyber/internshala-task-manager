from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Optional
from app.database import get_db
from app.models.task import Task
from app.schemas.task import TaskCreate, TaskUpdate, TaskResponse
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.utils.cache import cache_get, cache_set, cache_del, cache_del_pattern
from app.utils.logger import logger
import json

router = APIRouter(prefix="/tasks", tags=["Tasks"])

TASK_TTL = 30


def _task_to_dict(task: Task) -> dict:
    return {
        "id": str(task.id),
        "title": task.title,
        "description": task.description,
        "status": task.status,
        "priority": task.priority,
        "userId": str(task.user_id),
        "createdAt": task.created_at.isoformat(),
        "updatedAt": task.updated_at.isoformat(),
    }


@router.get("")
def get_tasks(
    status: Optional[str] = Query(None),
    priority: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    cache_key = f"tasks:{current_user.id}:{json.dumps({'status': status, 'priority': priority, 'search': search, 'page': page, 'limit': limit}, sort_keys=True)}"
    cached = cache_get(cache_key)
    if cached:
        logger.debug(f"Cache hit: {cache_key}")
        return {"success": True, "data": cached, "cached": True}

    query = db.query(Task)
    if current_user.role != "admin":
        query = query.filter(Task.user_id == current_user.id)
    if status:
        query = query.filter(Task.status == status)
    if priority:
        query = query.filter(Task.priority == priority)
    if search:
        query = query.filter(Task.title.ilike(f"%{search}%"))

    total = query.count()
    tasks = query.order_by(Task.created_at.desc()).offset((page - 1) * limit).limit(limit).all()

    data = {
        "tasks": [_task_to_dict(t) for t in tasks],
        "pagination": {"total": total, "page": page, "limit": limit, "totalPages": -(-total // limit)},
    }
    cache_set(cache_key, data, TASK_TTL)
    return {"success": True, "data": data}


@router.get("/{task_id}")
def get_task(task_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    cached = cache_get(f"task:{task_id}")
    if cached:
        return {"success": True, "data": {"task": cached}, "cached": True}

    query = db.query(Task).filter(Task.id == task_id)
    if current_user.role != "admin":
        query = query.filter(Task.user_id == current_user.id)
    task = query.first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    task_dict = _task_to_dict(task)
    cache_set(f"task:{task_id}", task_dict, TASK_TTL)
    return {"success": True, "data": {"task": task_dict}}


@router.post("", status_code=201)
def create_task(body: TaskCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    task = Task(
        title=body.title,
        description=body.description,
        status=body.status or "pending",
        priority=body.priority or "medium",
        user_id=current_user.id,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    cache_del_pattern(f"tasks:{current_user.id}:*")
    cache_del("admin:stats")
    logger.info(f"Task created: {task.id} by {current_user.id}")
    return {"success": True, "message": "Task created", "data": {"task": _task_to_dict(task)}}


@router.put("/{task_id}")
def update_task(task_id: str, body: TaskUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    query = db.query(Task).filter(Task.id == task_id)
    if current_user.role != "admin":
        query = query.filter(Task.user_id == current_user.id)
    task = query.first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    updates = body.model_dump(exclude_none=True)
    for key, val in updates.items():
        setattr(task, key, val)
    db.commit()
    db.refresh(task)

    cache_del(f"task:{task_id}")
    cache_del_pattern(f"tasks:{task.user_id}:*")
    cache_del("admin:stats")
    logger.info(f"Task updated: {task.id}")
    return {"success": True, "message": "Task updated", "data": {"task": _task_to_dict(task)}}


@router.delete("/{task_id}")
def delete_task(task_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    query = db.query(Task).filter(Task.id == task_id)
    if current_user.role != "admin":
        query = query.filter(Task.user_id == current_user.id)
    task = query.first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    user_id = task.user_id
    db.delete(task)
    db.commit()
    cache_del(f"task:{task_id}")
    cache_del_pattern(f"tasks:{user_id}:*")
    cache_del("admin:stats")
    logger.info(f"Task deleted: {task_id}")
    return {"success": True, "message": "Task deleted"}
