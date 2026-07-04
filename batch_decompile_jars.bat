@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

echo ============================================
echo 批量提取并反编译 fluxWMS jar 文件（完整版）
echo ============================================
echo.

set "SOURCE_DIR=D:\桌面\WMS_CLIENT_V431-天津 新"
set "TEMP_DIR=%~dp0temp_jar_extract_full"
set "OUTPUT_DIR=%~dp0decompiled_all_full"
set "CFR_JAR=%~dp0cfr_downloads\cfr_0.152.jar"

:: 创建临时目录
if not exist "%TEMP_DIR%" mkdir "%TEMP_DIR%"
if not exist "%OUTPUT_DIR%" mkdir "%OUTPUT_DIR%"

:: 查找所有 jar 文件（不仅是 wms 开头）
echo 正在搜索所有 jar 文件...
echo.

set /a count=0

for /r "%SOURCE_DIR%" %%f in (*.jar) do (
    set /a count+=1
    echo [!count!] 找到：%%~nxf
    
    :: 获取 jar 文件名（不含扩展名）
    set "JAR_NAME=%%~nf"
    
    :: 创建对应的输出目录
    set "JAR_OUTPUT_DIR=%TEMP_DIR%\!JAR_NAME!"
    if not exist "!JAR_OUTPUT_DIR!" mkdir "!JAR_OUTPUT_DIR!"
    
    :: 解压 jar 文件
    echo     正在解压到：!JAR_NAME!\
    cd /d "!JAR_OUTPUT_DIR!"
    jar xf "%%f" >nul 2>&1
    
    if errorlevel 1 (
        echo     ✗ 解压失败
    ) else (
        echo     ✓ 解压完成
    )
)

echo.
echo ============================================
echo 所有 jar 文件解压完成！
echo ============================================
echo.
echo 正在开始批量反编译...
echo.

:: 反编译所有 class 文件
set /a total_class=0
set /a success_class=0
set /a failed_class=0

for /r "%TEMP_DIR%" %%c in (*.class) do (
    set /a total_class+=1
    
    :: 获取相对路径
    set "CLASS_FILE=%%c"
    
    :: 反编译
    java -jar "%CFR_JAR%" --outputdir "%OUTPUT_DIR%" "%%c" >nul 2>&1
    
    if errorlevel 1 (
        set /a failed_class+=1
    ) else (
        set /a success_class+=1
    )
    
    :: 每 50 个显示一次进度
    set /a mod=!total_class! %% 50
    if !mod! equ 0 (
        echo 已处理 !total_class! 个 class 文件...
    )
)

echo.
echo ============================================
echo 反编译完成！
echo ============================================
echo.
echo 总计：!total_class! 个 class 文件
echo 成功：!success_class! 个
echo 失败：!failed_class! 个
echo.
echo 输出目录：%OUTPUT_DIR%
echo.

:: 清理临时目录
echo 是否清理临时文件？(Y/N)
set /p clean_choice=
if /i "!clean_choice!"=="Y" (
    rmdir /s /q "%TEMP_DIR%"
    echo 已清理临时目录
)

echo.
echo ============================================
echo 完成！按任意键退出...
echo ============================================
pause
