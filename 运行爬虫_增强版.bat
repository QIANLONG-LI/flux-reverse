@echo off
chcp 65001 >nul
echo ================================================
echo fluxWMS API 自动查询工具
echo ================================================
echo.

REM 检查 Python 是否安装
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未检测到 Python，请先安装 Python
    pause
    exit /b 1
)

echo [✓] Python 版本检查通过
echo.

REM 检查依赖库
echo [检查] 检查依赖库...
pip show requests >nul 2>&1
if %errorlevel% neq 0 (
    echo [安装] 正在安装 requests...
    pip install requests
)

pip show schedule >nul 2>&1
if %errorlevel% neq 0 (
    echo [安装] 正在安装 schedule...
    pip install schedule
)

echo [✓] 依赖库检查完成
echo.

REM 检查配置文件
if not exist config.json (
    echo [错误] config.json 不存在，请检查配置文件
    pause
    exit /b 1
)

echo [✓] 配置文件检查完成
echo.

REM 运行高级客户端
echo ================================================
echo 开始查询...
echo ================================================
echo.

python fluxwms_advanced.py --json

echo.
echo ================================================
echo 执行完成!
echo ================================================
echo.
echo 输出文件位置：output\ 目录
echo 日志文件：fluxwms_api.log
echo.

pause
