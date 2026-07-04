@echo off
chcp 65001 >nul

echo ========================================
echo 启动并行反编译任务
echo ========================================
echo.

echo [1/3] 启动原始脚本（所有 jar 文件）...
start "反编译脚本 1 - 全部" cmd /k "cd /d %~dp0 && batch_decompile_jars.bat"
timeout /t 2 /nobreak >nul

echo [2/3] 启动并行脚本 2（A-M 开头）...
start "反编译脚本 2 - A 到 M" cmd /k "cd /d %~dp0 && batch_decompile_parallel_2.bat"
timeout /t 2 /nobreak >nul

echo [3/3] 启动并行脚本 3（N-Z 开头）...
start "反编译脚本 3 - N 到 Z" cmd /k "cd /d %~dp0 && batch_decompile_parallel_3.bat"
timeout /t 2 /nobreak >nul

echo.
echo ========================================
echo ✅ 已启动 3 个并行反编译任务！
echo ========================================
echo.
echo 请查看弹出的 3 个命令窗口：
echo   - 窗口 1: 处理所有 jar 文件（已有）
echo   - 窗口 2: 处理 A-M 开头的 jar
echo   - 窗口 3: 处理 N-Z 开头的 jar
echo.
echo 预计完成时间：1-1.5 小时（比单独运行快 3 倍）
echo.
echo 您可以：
echo   1. 最小化这 3 个窗口，让它们在后台运行
echo   2. 随时查看窗口中的进度输出
echo   3. 等待 1 小时后检查输出目录
echo.
echo 输出目录：
echo   - decompiled_all_full  (脚本 1)
echo   - decompiled_part2     (脚本 2)
echo   - decompiled_part3     (脚本 3)
echo.
echo 完成后运行合并命令（在 PowerShell 中）：
echo   Copy-Item -Path "decompiled_all_full\*" -Destination "decompiled_merged\" -Recurse
echo   Copy-Item -Path "decompiled_part2\*" -Destination "decompiled_merged\" -Recurse
echo   Copy-Item -Path "decompiled_part3\*" -Destination "decompiled_merged\" -Recurse
echo.
pause
