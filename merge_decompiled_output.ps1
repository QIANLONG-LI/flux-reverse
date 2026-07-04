# 合并反编译输出目录脚本
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "开始合并反编译输出目录" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

$target = "d:\桌面\富勒抓包项目\decompiled_merged"
$source1 = "d:\桌面\富勒抓包项目\decompiled_all_full"
$source2 = "d:\桌面\富勒抓包项目\decompiled_all2"

# 创建目标目录
if (Test-Path $target) {
    Write-Host "⚠️  目标目录已存在，正在删除..." -ForegroundColor Yellow
    Remove-Item $target -Recurse -Force
}

New-Item -ItemType Directory -Path $target | Out-Null
Write-Host "✓ 创建目标目录：$target" -ForegroundColor Green

# 复制 source1 (decompiled_all_full)
Write-Host "`n[1/2] 正在复制 decompiled_all_full..." -ForegroundColor Cyan
$count1 = 0
Get-ChildItem $source1 -Recurse -File | ForEach-Object {
    $destPath = $_.FullName.Replace($source1, $target)
    $destDir = Split-Path $destPath -Parent
    if (!(Test-Path $destDir)) {
        New-Item -ItemType Directory -Path $destDir | Out-Null
    }
    Copy-Item $_.FullName -Destination $destPath -Force
    $count1++
    if ($count1 % 5000 -eq 0) {
        Write-Host "  已复制 $count1 个文件..." -ForegroundColor Gray
    }
}
Write-Host "✓ 完成！从 decompiled_all_full 复制了 $count1 个文件" -ForegroundColor Green

# 复制 source2 (decompiled_all2)，跳过已存在的文件
Write-Host "`n[2/2] 正在复制 decompiled_all2 (跳过重复文件)..." -ForegroundColor Cyan
$count2 = 0
$skipped = 0
Get-ChildItem $source2 -Recurse -File | ForEach-Object {
    $destPath = $_.FullName.Replace($source2, $target)
    if (!(Test-Path $destPath)) {
        $destDir = Split-Path $destPath -Parent
        if (!(Test-Path $destDir)) {
            New-Item -ItemType Directory -Path $destDir | Out-Null
        }
        Copy-Item $_.FullName -Destination $destPath -Force
        $count2++
    } else {
        $skipped++
    }
    if ($count2 % 1000 -eq 0) {
        Write-Host "  已复制 $count2 个文件 (跳过 $skipped 个)..." -ForegroundColor Gray
    }
}
Write-Host "✓ 完成！从 decompiled_all2 复制了 $count2 个新文件，跳过了 $skipped 个已存在文件" -ForegroundColor Green

# 统计结果
$totalJava = (Get-ChildItem $target -Recurse -Filter *.java | Measure-Object).Count
$totalClass = (Get-ChildItem $target -Recurse -Filter *.class | Measure-Object).Count

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "合并完成！" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "目标目录：$target" -ForegroundColor White
Write-Host "Java 文件总数：$totalJava" -ForegroundColor Green
Write-Host "Class 文件总数：$totalClass" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
