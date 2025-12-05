"""
邮件分析相关API
"""
from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel

from backend.services.model_service import ModelService
from backend.services.mail_parser import MailParser
from backend.services.db_service import DBService
from backend.config import ALLOWED_EXTENSIONS, MAX_FILE_SIZE

router = APIRouter()


class MailTextRequest(BaseModel):
    """邮件文本请求模型"""
    content: str


class AnalysisResponse(BaseModel):
    """分析结果响应模型"""
    summary: str
    phishing_prob: float
    is_spam: bool
    timestamp: str
    record_id: int | None = None


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_mail_text(request: MailTextRequest):
    """
    分析邮件文本
    
    - **content**: 邮件文本内容
    """
    if not request.content.strip():
        raise HTTPException(status_code=400, detail="邮件内容不能为空")
    
    if len(request.content) > 10000:
        raise HTTPException(status_code=400, detail="邮件内容过长，请限制在10000字符以内")
    
    # 调用模型分析
    model_service = ModelService()
    result = await model_service.analyze(request.content)
    
    # 保存到数据库
    db_service = DBService()
    record_id = await db_service.save_record(
        content=request.content,
        summary=result["summary"],
        phishing_prob=result["phishing_prob"],
        is_spam=result["is_spam"]
    )
    
    return AnalysisResponse(
        summary=result["summary"],
        phishing_prob=result["phishing_prob"],
        is_spam=result["is_spam"],
        timestamp=result["timestamp"],
        record_id=record_id
    )


@router.post("/analyze-file", response_model=AnalysisResponse)
async def analyze_mail_file(file: UploadFile = File(...)):
    """
    分析邮件文件
    
    支持 .txt 和 .eml 格式
    """
    # 检查文件扩展名
    file_ext = "." + file.filename.split(".")[-1].lower() if "." in file.filename else ""
    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400, 
            detail=f"不支持的文件格式，仅支持: {', '.join(ALLOWED_EXTENSIONS)}"
        )
    
    # 读取文件内容
    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="文件过大，请限制在1MB以内")
    
    # 解析邮件内容
    parser = MailParser()
    try:
        mail_content = parser.parse(content, file_ext)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"邮件解析失败: {str(e)}")
    
    # 调用模型分析
    model_service = ModelService()
    result = await model_service.analyze(mail_content)
    
    # 保存到数据库
    db_service = DBService()
    record_id = await db_service.save_record(
        content=mail_content,
        summary=result["summary"],
        phishing_prob=result["phishing_prob"],
        is_spam=result["is_spam"]
    )
    
    return AnalysisResponse(
        summary=result["summary"],
        phishing_prob=result["phishing_prob"],
        is_spam=result["is_spam"],
        timestamp=result["timestamp"],
        record_id=record_id
    )

