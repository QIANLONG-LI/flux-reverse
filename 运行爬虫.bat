@echo off
chcp 65001 >nul
cls
echo ============================================
echo 🚀 fluxWMS 自动化爬虫
echo ============================================
echo.
echo 正在启动...
echo.

REM 检查是否以管理员身份运行
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo ⚠️  检测到未以管理员身份运行！
    echo.
    echo 正在请求管理员权限...
    echo.
    powershell -Command "Start-Process '%~f0' -Verb RunAs"
    exit /b
)

echo ✅ 管理员权限已获取
echo.

REM 切换到脚本所在目录
cd /d "%~dp0"

REM 运行爬虫脚本
python auto_spider.py

echo.
echo ============================================
echo 按任意键退出...
pause >nul
