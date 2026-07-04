@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

:: 并行反编译脚本 3 - 处理 N-Z 开头的 jar 文件
set "SOURCE_DIR=D:\桌面\WMS_CLIENT_V431-天津 新"
set "TEMP_DIR=%~dp0temp_jar_extract_part3"
set "OUTPUT_DIR=%~dp0decompiled_part3"
set "CFR_PATH=%~dp0cfr_0.152.jar"

echo ========================================
echo 并行反编译脚本 3 启动
echo 处理范围：N-Z 开头的 jar 文件
echo ========================================

:: 创建临时目录
if not exist "%TEMP_DIR%" mkdir "%TEMP_DIR%"
if not exist "%OUTPUT_DIR%" mkdir "%OUTPUT_DIR%"

:: 解压 jar 文件 (N-Z 开头)
echo [1/3] 正在解压 N-Z 开头的 jar 文件...
set "jar_count=0"
for /r "%SOURCE_DIR%" %%f in (n*.jar,o*.jar,p*.jar,q*.jar,r*.jar,s*.jar,t*.jar,u*.jar,v*.jar,w*.jar,x*.jar,y*.jar,z*.jar) do (
    set /a jar_count+=1
    echo 正在解压：%%~nxf
    cd /d "%TEMP_DIR%"
    jar -xf "%%f"
)
echo N-Z 开头 jar 文件解压完成！共 !jar_count! 个

:: 统计 class 文件
for %%f in ("%TEMP_DIR%\*.class") do set /a class_count+=1
echo 待反编译的 class 文件：!class_count! 个

:: 开始反编译
echo [2/3] 开始反编译 N-Z 开头的 class 文件...
set "processed=0"
for /r "%TEMP_DIR%" %%f in (*.class) do (
    set /a processed+=1
    echo [脚本 3] 已处理 !processed! 个 class 文件 - %%~nxf
    java -jar "%CFR_PATH%" "%%f" --outputdir "%OUTPUT_DIR%" --caseinsensitivefs true 2>nul
)

echo [3/3] 全部完成！
echo 输出目录：%OUTPUT_DIR%
pause
