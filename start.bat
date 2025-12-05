@echo off
chcp 65001 >nul
echo ========================================
echo   MailAssistant - 一键启动
echo ========================================
echo.

:: 激活 conda 环境
call conda activate MailAssistant

if %errorlevel% neq 0 (
    echo [错误] 环境激活失败
    echo 请先运行: conda create -n MailAssistant python=3.10 -y
    pause
    exit /b 1
)

echo [√] 环境已激活
echo [*] 正在启动服务...
echo.

:: 启动服务
python run.py

pause

