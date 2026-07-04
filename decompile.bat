@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

if "%~1"=="" (
    echo ============================================
    echo CFR Java 反编译器
    echo ============================================
    echo.
    echo 用法：decompile.bat ^<class 文件路径^> [输出目录]
    echo.
    echo 示例:
    echo   decompile.bat "D:\桌面\富勒抓包项目\extracted_classes\sh\cn\com\flux\client\server\HttpClientManager.class"
    echo.
    echo ============================================
    pause
    exit /b 1
)

set "CLASS_FILE=%~1"
set "OUTPUT_DIR=%~2"

if "%OUTPUT_DIR%"=="" set "OUTPUT_DIR=%~dp0decompiled_output"

if not exist "%OUTPUT_DIR%" mkdir "%OUTPUT_DIR%"

echo ============================================
echo 反编译：%CLASS_FILE%
echo 输出到：%OUTPUT_DIR%
echo ============================================
echo.

java -jar "%~dp0cfr_downloads\cfr_0.152.jar" --outputdir "%OUTPUT_DIR%" "%CLASS_FILE%"

if errorlevel 1 (
    echo.
    echo ✗ 反编译失败
    echo.
    pause
    exit /b 1
)

echo.
echo ============================================
echo ✓ 反编译完成！
echo ============================================
echo.
echo 生成的文件:
for /r "%OUTPUT_DIR%" %%f in (*.java) do (
    echo   ||-- %%~nxf
)
echo.
echo 文件位置：%OUTPUT_DIR%
echo.
pause
