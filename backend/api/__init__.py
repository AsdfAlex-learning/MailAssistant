"""
API路由模块
"""
from fastapi import APIRouter

from backend.api.mail import router as mail_router
from backend.api.history import router as history_router

router = APIRouter()

router.include_router(mail_router, prefix="/mail", tags=["邮件分析"])
router.include_router(history_router, prefix="/history", tags=["历史记录"])

