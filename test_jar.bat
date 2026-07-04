@echo off
chcp 65001 >nul
echo ========================================
echo 测试脚本运行状态
echo ========================================
echo.
echo 当前目录：%CD%
echo.
echo 正在测试 jar 命令...
jar --version
echo.
echo 测试完成！
echo.
pause
