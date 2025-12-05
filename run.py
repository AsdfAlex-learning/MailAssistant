"""
MailAssistant 启动脚本
"""
import uvicorn
from backend.config import API_HOST, API_PORT

if __name__ == "__main__":
    print("=" * 50)
    print("  MailAssistant - AI邮件助理")
    print("=" * 50)
    print(f"\n启动服务器: http://localhost:{API_PORT}")
    print("按 Ctrl+C 停止服务器\n")
    
    uvicorn.run(
        "backend.main:app",
        host=API_HOST,
        port=API_PORT,
        reload=True
    )

