@echo off
chcp 65001 >nul
echo ========================================
echo   MailAssistant - 环境激活脚本
echo ========================================
echo.

:: 激活 conda 环境
call conda activate MailAssistant

if %errorlevel% neq 0 (
    echo [错误] 环境激活失败，请确认已创建 MailAssistant 环境
    echo 创建命令: conda create -n MailAssistant python=3.10 -y
    pause
    exit /b 1
)

echo [成功] 已激活 MailAssistant 环境
echo.
echo 可用命令:
echo   python run.py    - 启动服务
echo   pip install -r requirements.txt - 安装依赖
echo.

:: 保持命令行窗口打开
cmd /k

