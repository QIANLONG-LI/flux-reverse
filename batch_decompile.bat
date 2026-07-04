@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

echo ============================================
echo 批量反编译所有 class 文件
echo ============================================
echo.

set "SOURCE_DIR=%~dp0extracted_classes"
set "OUTPUT_DIR=%~dp0decompiled_all"
set "CFR_JAR=%~dp0cfr_downloads\cfr_0.152.jar"

if not exist "%OUTPUT_DIR%" mkdir "%OUTPUT_DIR%"

set /a count=0
set /a success=0
set /a failed=0

echo 正在搜索 class 文件...
echo.

for /r "%SOURCE_DIR%" %%f in (*.class) do (
    set /a count+=1
    set "CLASS_FILE=%%f"
    
    :: 获取相对路径
    set "REL_PATH=%%f"
    set "REL_PATH=!REL_PATH:%SOURCE_DIR%\=!"
    
    echo [!count!] 反编译：!REL_PATH!
    
    java -jar "%CFR_JAR%" --outputdir "%OUTPUT_DIR%" "%%f" >nul 2>&1
    
    if errorlevel 1 (
        echo     ✗ 失败
        set /a failed+=1
    ) else (
        echo     ✓ 成功
        set /a success+=1
    )
)

echo.
echo ============================================
echo 批量反编译完成！
echo ============================================
echo.
echo 总计：!count! 个文件
echo 成功：!success! 个
echo 失败：!failed! 个
echo.
echo 输出目录：%OUTPUT_DIR%
echo.

pause
