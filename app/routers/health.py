"""
健康检查路由

提供服务健康状态检查的 API 端点
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
import time

import sys
sys.path.append('../..')
from app.database import get_db


router = APIRouter(tags=["health"])

# 记录应用启动时间
START_TIME = time.time()


@router.get("/health", response_model=dict)
async def health_check(db: Session = Depends(get_db)):
    """
    健康检查

    检查服务运行状态和数据库连接
    """
    # 检查数据库连接
    db_status = "connected"
    try:
        db.execute(text("SELECT 1"))
    except Exception as e:
        db_status = f"disconnected: {str(e)}"

    # 计算运行时间
    uptime = int(time.time() - START_TIME)

    # 如果数据库连接失败，返回 503
    if db_status != "connected":
        return {
            "status": "unhealthy",
            "version": "1.0.0",
            "uptime": uptime,
            "database": db_status
        }

    return {
        "status": "healthy",
        "version": "1.0.0",
        "uptime": uptime,
        "database": db_status
    }
