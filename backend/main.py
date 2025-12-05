"""
MailAssistant 主入口文件
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.config import CORS_ORIGINS, BASE_DIR
from backend.api import router as api_router
from backend.services.model_service import ModelService
from backend.services.db_service import DBService


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时初始化CSV数据存储
    DBService()  # 初始化时会自动创建CSV文件
    
    # 预加载模型（可选，首次请求时也会自动加载）
    # model_service = ModelService()
    # await model_service.load_model()
    
    yield
    
    # 关闭时清理资源
    pass


app = FastAPI(
    title="MailAssistant",
    description="本地AI邮件助理 - 邮件总结、钓鱼检测、垃圾邮件识别",
    version="1.0.0",
    lifespan=lifespan
)

# CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册API路由
app.include_router(api_router, prefix="/api")

# 挂载静态文件（前端页面）
frontend_path = BASE_DIR / "frontend"
if frontend_path.exists():
    app.mount("/", StaticFiles(directory=str(frontend_path), html=True), name="static")


@app.get("/health")
async def health_check():
    """健康检查接口"""
    return {"status": "healthy", "message": "MailAssistant is running"}


if __name__ == "__main__":
    import uvicorn
    from backend.config import API_HOST, API_PORT
    
    uvicorn.run(
        "backend.main:app",
        host=API_HOST,
        port=API_PORT,
        reload=True
    )

