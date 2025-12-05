"""
配置文件
"""
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).resolve().parent.parent

# 数据库配置
DATABASE_URL = f"sqlite+aiosqlite:///{BASE_DIR}/data/mail_assistant.db"

# 模型配置
MODEL_NAME = "IDEA-CCNL/Wenzhong-GPT2-110M"
MODEL_CACHE_DIR = BASE_DIR / "models"
MAX_INPUT_LENGTH = 256
MAX_NEW_TOKENS = 100
TEMPERATURE = 0.7

# API配置
API_HOST = "0.0.0.0"
API_PORT = 8000
CORS_ORIGINS = ["*"]

# 文件上传配置
ALLOWED_EXTENSIONS = {".txt", ".eml"}
MAX_FILE_SIZE = 1024 * 1024  # 1MB

