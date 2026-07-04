@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

:: 并行反编译脚本 2 - 处理 A-M 开头的 jar 文件
set "SOURCE_DIR=D:\桌面\WMS_CLIENT_V431-天津 新"
set "TEMP_DIR=%~dp0temp_jar_extract_part2"
set "OUTPUT_DIR=%~dp0decompiled_part2"
set "CFR_PATH=%~dp0cfr_0.152.jar"

echo ========================================
echo 并行反编译脚本 2 启动
echo 处理范围：A-M 开头的 jar 文件
echo ========================================

:: 创建临时目录
if not exist "%TEMP_DIR%" mkdir "%TEMP_DIR%"
if not exist "%OUTPUT_DIR%" mkdir "%OUTPUT_DIR%"

:: 解压 jar 文件 (A-M 开头)
echo [1/3] 正在解压 A-M 开头的 jar 文件...
set "jar_count=0"

for /r "%SOURCE_DIR%" %%f in (a*.jar,b*.jar,c*.jar,d*.jar,e*.jar,f*.jar,g*.jar,h*.jar,i*.jar,j*.jar,k*.jar,l*.jar,m*.jar) do (
    set /a jar_count+=1
    echo [!jar_count!] 找到：%%~nxf
    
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

echo A-M 开头 jar 文件解压完成！共 !jar_count! 个

:: 统计 class 文件
for %%f in ("%TEMP_DIR%\*.class") do set /a class_count+=1
echo 待反编译的 class 文件：!class_count! 个

:: 开始反编译
echo [2/3] 开始反编译 A-M 开头的 class 文件...
set "processed=0"
for /r "%TEMP_DIR%" %%f in (*.class) do (
    set /a processed+=1
    echo [脚本 2] 已处理 !processed! 个 class 文件 - %%~nxf
    java -jar "%CFR_PATH%" "%%f" --outputdir "%OUTPUT_DIR%" --caseinsensitivefs true 2>nul
)

echo [3/3] 全部完成！
echo 输出目录：%OUTPUT_DIR%
pause
