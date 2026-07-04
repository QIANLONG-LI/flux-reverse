"""
简单检查 fluxWMS.exe
"""

exe_path = r"D:\桌面\WMS_CLIENT_V431-天津 新\fluxWMS.exe"

print("=" * 80)
print("fluxWMS.exe 快速分析")
print("=" * 80)

# 读取整个文件
with open(exe_path, 'rb') as f:
    content = f.read()
    
print(f"\n文件大小：{len(content):,} 字节")
print(f"文件头：{content[:4].hex()}")

# 搜索关键字符串
print(f"\n[搜索关键字符串]")

search_strings = [
    b'RCTS',
    b'TORCS', 
    b'sqlquery',
    b'fluxWmsV3Serv',
]

for search_str in search_strings:
    count = content.count(search_str)
    if count > 0:
        print(f"  ✓ '{search_str.decode()}' 出现 {count} 次")

print("\n[下一步]")
print("  请用 dnSpy 打开 fluxWMS.exe")
print("  然后搜索这些字符串找到关键代码")
