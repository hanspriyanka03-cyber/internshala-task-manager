from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models.user import User
from app.models.task import Task
from app.schemas.auth import UserResponse
from app.dependencies.auth import get_current_admin
from app.utils.cache import cache_get, cache_set, cache_del, cache_del_pattern
from app.utils.logger import logger

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/users")
def get_all_users(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    cache_key = f"admin:users:{page}:{limit}"
    cached = cache_get(cache_key)
    if cached:
        return {"success": True, "data": cached, "cached": True}

    total = db.query(User).count()
    users = db.query(User).order_by(User.created_at.desc()).offset((page - 1) * limit).limit(limit).all()
    data = {
        "users": [UserResponse.model_validate(u).model_dump() for u in users],
        "pagination": {"total": total, "page": page, "limit": limit, "totalPages": -(-total // limit)},
    }
    cache_set(cache_key, data, 60)
    return {"success": True, "data": data}


@router.delete("/users/{user_id}")
def delete_user(user_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_admin)):
    if str(current_user.id) == user_id:
        raise HTTPException(status_code=400, detail="Cannot delete your own account")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    db.delete(user)
    db.commit()
    cache_del_pattern("admin:users:*")
    cache_del("admin:stats")
    logger.info(f"User {user_id} deleted by admin {current_user.id}")
    return {"success": True, "message": "User deleted"}


@router.get("/stats")
def get_stats(db: Session = Depends(get_db), _: User = Depends(get_current_admin)):
    cached = cache_get("admin:stats")
    if cached:
        return {"success": True, "data": cached, "cached": True}

    total_users = db.query(User).count()
    total_tasks = db.query(Task).count()
    tasks_by_status = (
        db.query(Task.status, func.count(Task.id).label("count"))
        .group_by(Task.status)
        .all()
    )
    data = {
        "totalUsers": total_users,
        "totalTasks": total_tasks,
        "tasksByStatus": [{"status": s, "count": str(c)} for s, c in tasks_by_status],
    }
    cache_set("admin:stats", data, 60)
    return {"success": True, "data": data}
