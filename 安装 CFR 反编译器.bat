@echo off
echo ============================================
echo 下载并安装 CFR Java 反编译器
echo ============================================
echo.

:: 设置下载路径
set DOWNLOAD_DIR=%~dp0cfr_downloads
set CFR_URL=https://www.benf.org/other/cfr/cfr_0.152.jar
set CFR_PATH=%DOWNLOAD_DIR%\cfr_0.152.jar

echo [1/3] 创建下载目录...
if not exist "%DOWNLOAD_DIR%" mkdir "%DOWNLOAD_DIR%"
echo   ✓ 完成

echo.
echo [2/3] 下载 CFR...
:: 使用 PowerShell 下载
powershell -Command "& {Invoke-WebRequest -Uri '%CFR_URL%' -OutFile '%CFR_PATH%'}"

if exist "%CFR_PATH%" (
    echo   ✓ CFR 下载成功: %CFR_PATH%
) else (
    echo   ✗ 下载失败，请手动从以下地址下载:
    echo      https://www.benf.org/other/cfr/
    goto :manual
)

echo.
echo [3/3] 创建快捷批处理...

:: 创建反编译脚本
(
echo @echo off
echo setlocal enabledelayedexpansion
echo.
echo if "%%~1"=="" ^(
echo     echo Usage: decompile.bat ^<class file^> ^[output dir^]
echo     exit /b 1
echo ^)
echo.
echo set "CLASS_FILE=%%~1"
echo set "OUTPUT_DIR=%%~2"
echo.
echo if "%%OUTPUT_DIR%%"=="" set "OUTPUT_DIR=%DOWNLOAD_DIR%\output"
echo.
echo if not exist "%%OUTPUT_DIR%%" mkdir "%%OUTPUT_DIR%%"
echo.
echo echo ============================================
echo echo 反编译：%%CLASS_FILE%%
echo echo 输出到：%%OUTPUT_DIR%%
echo echo ============================================
echo echo.
echo.
echo java -jar "%CFR_PATH%" --outputdir "%%OUTPUT_DIR%%" "%%CLASS_FILE%%"
echo.
echo if errorlevel 1 ^(
echo     echo.
echo     echo ✗ 反编译失败
echo     echo 可能原因:
echo     echo   1. Java 未安装或未配置 PATH
echo     echo   2. class 文件损坏
echo     echo.
echo     pause
echo     exit /b 1
echo ^)
echo.
echo echo ============================================
echo echo ✓ 反编译完成！
echo echo 输出目录：%%OUTPUT_DIR%%
echo ============================================
echo.
echo :: 显示生成的文件
echo for /r "%%OUTPUT_DIR%%" %%f in (*.java) do ^(
echo     echo   ^|^|── %%~nxf
echo ^)
echo.
echo pause
) > "%~dp0decompile.bat"

echo   ✓ 创建完成：%~dp0decompile.bat

echo.
echo ============================================
echo ✓ CFR 安装完成！
echo ============================================
echo.
echo 使用方法:
echo   1. 运行：decompile.bat ^<class 文件路径^>
echo.
echo   示例:
echo     decompile.bat "D:\桌面\富勒抓包项目\extracted_classes\sh\cn\com\flux\client\server\HttpClientManager.class"
echo.
echo   2. 或双击 decompile.bat 然后把 class 文件拖进去
echo.
echo ============================================
echo.

pause
goto :eof

:manual
echo.
echo ============================================
echo 手动安装说明
echo ============================================
echo.
echo 1. 打开浏览器访问：https://www.benf.org/other/cfr/
echo.
echo 2. 下载 cfr_0.152.jar
echo.
echo 3. 将 jar 文件放到：%DOWNLOAD_DIR%
echo.
echo 4. 重新运行本脚本
echo.
echo ============================================
pause
