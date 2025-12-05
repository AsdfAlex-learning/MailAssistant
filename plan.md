# MailAssistant 项目规划文档
## 一、项目概述
### 1.1 项目目标
开发一款本地化运行的AI邮件助理工具MailAssistant，基于轻量级模型`IDEA-CCNL/Wenzhong-GPT2-110M`实现邮件内容总结（50字以内一句话总结）、钓鱼邮件风险概率评估、垃圾邮件识别功能，通过前后端分离的Web界面实现交互，预留集成到个人网站的扩展能力。

### 1.2 核心功能
- 邮件内容解析：支持粘贴邮件文本或上传邮件文件（.txt/.eml）解析内容；
- AI总结：生成50字以内的邮件核心内容总结；
- 风险检测：输出钓鱼邮件概率评分（0-100%）及垃圾邮件判定结果；
- 交互界面：简洁的Web页面，支持输入、结果展示及历史记录查看。

### 1.3 技术栈
| 模块         | 技术选型                                                                 |
|--------------|--------------------------------------------------------------------------|
| 核心模型     | IDEA-CCNL/Wenzhong-GPT2-110M（Hugging Face Transformers加载）|
| 后端框架     | FastAPI（接口开发、模型调用、数据处理）|
| 前端技术     | HTML+CSS+JavaScript（原生开发，或轻量框架如Vue3）|
| 数据存储     | SQLite（本地轻量数据库，存储检测记录、邮件摘要）|
| 环境依赖     | Python 3.9+、PyTorch、Transformers、Uvicorn、Pandas等                  |

## 二、开发计划（8周）
### 第1-2周：环境搭建与数据准备
#### 1. 环境配置
- 搭建Python虚拟环境，安装依赖：
  ```bash
  pip install torch transformers fastapi uvicorn sqlite3 pandas python-multipart
  ```
- 测试模型本地加载：通过Hugging Face Transformers加载`IDEA-CCNL/Wenzhong-GPT2-110M`，验证基础生成功能。

#### 2. 数据集准备
- 从个人邮箱导出邮件数据（课程提醒、广告、账户通知等），整理为`邮件文本-标签`格式的数据集；
- 标注分类标签：正常邮件/垃圾邮件，钓鱼邮件标注风险等级（0-100%），样本量建议200-300条；
- 数据清洗：去除冗余内容，统一文本格式，提取邮件主题+正文拼接为输入文本。

### 第3-4周：模型微调与功能开发
#### 1. 模型微调
- 任务设计：构建多任务训练目标，输入邮件文本，输出格式为：
  ```
  【总结】邮件核心内容（50字内）
  【钓鱼概率】XX%
  【垃圾邮件】是/否
  ```
- 微调策略：使用LoRA轻量化微调（减少显存占用），设置参数：
  - `max_length=256`、`batch_size=2`、`learning_rate=5e-5`、训练轮次10-20轮；
- 验证微调效果：用测试集评估总结准确性、分类准确率，调整prompt模板优化输出格式。

#### 2. 后端接口开发
- 基础接口设计：
  - `/api/analyze`：接收邮件文本/文件，返回分析结果（总结、钓鱼概率、垃圾邮件判定）；
  - `/api/history`：查询历史检测记录；
  - `/api/clear`：清空历史记录（可选）；
- 数据处理逻辑：实现邮件文本提取、模型调用、结果格式化功能；
- 数据库设计：创建`mail_records`表，字段包括`id`、`content`、`summary`、`phishing_prob`、`is_spam`、`create_time`。

### 第5-6周：前端页面开发
#### 1. 页面结构设计
- 首页：输入区（文本框/文件上传）、提交按钮、结果展示区；
- 历史记录页：展示过往检测记录，支持筛选/删除；
- 样式风格：简洁轻量化，适配移动端/桌面端，复用现有Web项目的CSS框架（如Bootstrap）。

#### 2. 交互功能实现
- 前端调用后端接口：通过AJAX/axios实现异步请求，展示加载状态；
- 结果可视化：用进度条展示钓鱼概率，用标签区分垃圾邮件/正常邮件；
- 历史记录管理：加载/删除历史数据，与后端`/api/history`接口联动。

### 第7-8周：集成测试与优化
#### 1. 功能测试
- 单元测试：验证模型调用、接口返回格式、数据库读写正确性；
- 场景测试：用不同类型邮件（课程提醒、广告、钓鱼样本）测试总结和分类效果；
- 性能测试：优化本地推理速度，确保单封邮件分析耗时<3秒。

#### 2. 优化与扩展
- 输出格式优化：强制模型按固定格式返回结果，避免格式混乱；
- 异常处理：添加文本长度限制、文件格式校验、模型调用失败兜底逻辑；
- 扩展性预留：设计前端组件化结构，便于后续集成到个人网站；提供API文档，支持其他系统调用。

## 三、技术细节
### 3.1 模型调用示例
```python
from transformers import GPT2Tokenizer, GPT2LMHeadModel

tokenizer = GPT2Tokenizer.from_pretrained("IDEA-CCNL/Wenzhong-GPT2-110M")
model = GPT2LMHeadModel.from_pretrained("IDEA-CCNL/Wenzhong-GPT2-110M")

def analyze_mail(text):
    prompt = f"分析邮件：{text}\n【总结】\n【钓鱼概率】\n【垃圾邮件】"
    inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=256)
    outputs = model.generate(**inputs, max_new_tokens=100, temperature=0.7)
    result = tokenizer.decode(outputs[0], skip_special_tokens=True)
    return parse_result(result)  # 解析结果为结构化数据
```

### 3.2 后端接口示例（FastAPI）
```python
from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel

app = FastAPI()

class MailText(BaseModel):
    content: str

@app.post("/api/analyze")
async def analyze_mail(text: MailText):
    result = analyze_mail(text.content)  # 调用模型分析函数
    return {
        "summary": result["summary"],
        "phishing_prob": result["phishing_prob"],
        "is_spam": result["is_spam"],
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
```

### 3.3 数据库表结构
```sql
CREATE TABLE IF NOT EXISTS mail_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    content TEXT NOT NULL,
    summary TEXT,
    phishing_prob REAL,
    is_spam BOOLEAN,
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

## 四、部署与扩展
### 4.1 本地部署
- 后端：通过Uvicorn启动FastAPI服务，命令：`uvicorn main:app --host 0.0.0.0 --port 8000`；
- 前端：将静态页面部署到Nginx或直接通过浏览器打开，配置后端接口地址。

### 4.2 扩展规划
- 个人网站集成：将前端页面作为子页面嵌入个人网站，通过iframe或API对接；
- 邮件自动同步：接入邮箱IMAP/SMTP服务，实现自动抓取邮件分析；
- 模型升级：预留替换为更优轻量级模型（如Qwen2-0.5B）的接口适配能力。

## 五、风险与解决方案
| 风险点                 | 解决方案                                                                 |
|------------------------|--------------------------------------------------------------------------|
| 模型输出格式不稳定     | 设计严格的prompt模板，添加结果解析正则表达式，格式错误时重新生成         |
| 本地推理速度慢         | 对模型进行量化（INT8），使用Transformers的`pipeline`加速推理             |
| 数据集标注不足         | 采用半监督学习，先用模型预标注，人工修正错误样本，逐步扩充数据集         |

## 六、预期成果
- 可本地运行的MailAssistant工具，支持邮件分析核心功能；
- 前后端分离的Web交互界面，包含输入、结果展示、历史记录模块；
- 项目源码及部署文档，可直接复用或扩展到个人网站。