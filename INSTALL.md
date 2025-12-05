# MailAssistant 安装与部署指南

## 📋 系统要求

- **操作系统**: Windows 10/11, Linux, macOS
- **Python版本**: 3.10+
- **内存**: 建议 4GB 以上（模型加载需要）
- **磁盘空间**: 约 1GB（含模型缓存）

## 🔧 环境配置

### 方式一：使用 Conda（推荐）

```bash
# 1. 创建conda环境
conda create -n MailAssistant python=3.10 -y

# 2. 激活环境
conda activate MailAssistant

# 3. 安装依赖
pip install -r requirements.txt
```

### 方式二：使用 venv

```bash
# 1. 创建虚拟环境
python -m venv venv

# 2. 激活环境 (Windows)
.\venv\Scripts\activate

# 2. 激活环境 (Linux/Mac)
source venv/bin/activate

# 3. 安装依赖
pip install -r requirements.txt
```

## 🚀 启动服务

### Windows 快捷方式（推荐）

双击运行以下批处理脚本：

| 脚本 | 功能 |
|------|------|
| `activate_env.bat` | 激活环境并打开命令行 |
| `start.bat` | 一键激活环境并启动服务 |

### 手动启动

```bash
# 确保已激活环境
conda activate MailAssistant

# 启动服务
python run.py
```

启动成功后访问: http://localhost:8000

## 📁 项目结构

```
MailAssistant/
├── backend/                 # 后端代码
│   ├── api/                # API路由
│   │   ├── __init__.py
│   │   ├── mail.py         # 邮件分析接口
│   │   └── history.py      # 历史记录接口
│   ├── services/           # 服务层
│   │   ├── __init__.py
│   │   ├── model_service.py    # AI模型服务
│   │   ├── db_service.py       # 数据库服务
│   │   └── mail_parser.py      # 邮件解析服务
│   ├── __init__.py
│   ├── config.py           # 配置文件
│   ├── database.py         # 数据库配置
│   ├── models.py           # 数据模型
│   └── main.py             # 应用入口
├── frontend/               # 前端代码
│   ├── css/
│   │   └── style.css       # 样式文件
│   ├── js/
│   │   └── app.js          # 前端逻辑
│   └── index.html          # 主页面
├── data/                   # 数据目录（SQLite数据库）
├── models/                 # 模型缓存目录
├── requirements.txt        # Python依赖
├── run.py                  # 启动脚本
└── README.md               # 项目说明
```

## 📖 API文档

启动服务后，可访问以下地址查看交互式API文档：

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### 主要接口

| 接口 | 方法 | 描述 |
|------|------|------|
| `/api/mail/analyze` | POST | 分析邮件文本 |
| `/api/mail/analyze-file` | POST | 分析邮件文件 |
| `/api/history/list` | GET | 获取历史记录（支持分页筛选） |
| `/api/history/{id}` | GET | 获取单条记录详情 |
| `/api/history/{id}` | DELETE | 删除单条记录 |
| `/api/history/` | DELETE | 清空所有记录 |

## ⚙️ 配置说明

配置文件位于 `backend/config.py`，可修改以下参数：

```python
# 模型配置
MODEL_NAME = "IDEA-CCNL/Wenzhong-GPT2-110M"  # 使用的模型
MAX_INPUT_LENGTH = 256                        # 最大输入长度
MAX_NEW_TOKENS = 100                          # 最大生成token数
TEMPERATURE = 0.7                             # 生成温度

# 服务配置
API_HOST = "0.0.0.0"                          # 监听地址
API_PORT = 8000                               # 监听端口

# 文件上传配置
ALLOWED_EXTENSIONS = {".txt", ".eml"}         # 允许的文件格式
MAX_FILE_SIZE = 1024 * 1024                   # 最大文件大小 (1MB)
```

## 🔧 开发模式

### 使用Mock模型（快速测试）

首次运行时会自动下载AI模型（约500MB），如需快速测试前后端功能，可使用模拟模型：

在 `backend/api/mail.py` 中修改导入：

```python
# 将
from backend.services.model_service import ModelService

# 改为
from backend.services.model_service import MockModelService as ModelService
```

### 热重载开发

启动脚本默认启用热重载，修改代码后会自动重启：

```bash
python run.py
```

如需关闭热重载，修改 `run.py` 中的 `reload=False`。

## ❓ 常见问题

### 1. 模型下载失败

如果从Hugging Face下载模型失败，可尝试：

```bash
# 设置镜像源
set HF_ENDPOINT=https://hf-mirror.com
python run.py
```

### 2. CUDA相关错误

如果没有GPU或CUDA环境，模型会自动使用CPU运行，无需额外配置。

### 3. 端口占用

修改 `backend/config.py` 中的 `API_PORT` 为其他端口。

## 🌐 生产部署

### 使用 Uvicorn 直接部署

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --workers 2
```

### 使用 Nginx 反向代理

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Docker 部署（待完善）

```dockerfile
# Dockerfile 示例
FROM python:3.10-slim

WORKDIR /app
COPY . .
RUN pip install -r requirements.txt

EXPOSE 8000
CMD ["python", "run.py"]
```
