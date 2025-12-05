"""
历史记录相关API
"""
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import List, Optional

from backend.services.db_service import DBService

router = APIRouter()


class HistoryRecord(BaseModel):
    """历史记录模型"""
    id: int
    content: str
    summary: str
    phishing_prob: float
    is_spam: bool
    create_time: str


class HistoryListResponse(BaseModel):
    """历史记录列表响应"""
    total: int
    records: List[HistoryRecord]


@router.get("/list", response_model=HistoryListResponse)
async def get_history_list(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=50, description="每页数量"),
    is_spam: Optional[bool] = Query(None, description="筛选垃圾邮件")
):
    """
    获取历史记录列表
    
    支持分页和筛选
    """
    db_service = DBService()
    records, total = await db_service.get_records(
        page=page,
        page_size=page_size,
        is_spam=is_spam
    )
    
    return HistoryListResponse(
        total=total,
        records=[
            HistoryRecord(
                id=r.id,
                content=r.content[:200] + "..." if len(r.content) > 200 else r.content,
                summary=r.summary,
                phishing_prob=r.phishing_prob,
                is_spam=r.is_spam,
                create_time=r.create_time.strftime("%Y-%m-%d %H:%M:%S")
            )
            for r in records
        ]
    )


@router.get("/{record_id}", response_model=HistoryRecord)
async def get_history_detail(record_id: int):
    """
    获取单条历史记录详情
    """
    db_service = DBService()
    record = await db_service.get_record_by_id(record_id)
    
    if not record:
        raise HTTPException(status_code=404, detail="记录不存在")
    
    return HistoryRecord(
        id=record.id,
        content=record.content,
        summary=record.summary,
        phishing_prob=record.phishing_prob,
        is_spam=record.is_spam,
        create_time=record.create_time.strftime("%Y-%m-%d %H:%M:%S")
    )


@router.delete("/{record_id}")
async def delete_history_record(record_id: int):
    """
    删除单条历史记录
    """
    db_service = DBService()
    success = await db_service.delete_record(record_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="记录不存在")
    
    return {"message": "删除成功"}


@router.delete("/")
async def clear_history():
    """
    清空所有历史记录
    """
    db_service = DBService()
    count = await db_service.clear_all_records()
    
    return {"message": f"已清空 {count} 条记录"}

