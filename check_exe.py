"""
检查 fluxWMS.exe 的文件类型和结构
"""

import os

exe_path = r"D:\桌面\WMS_CLIENT_V431-天津 新\fluxWMS.exe"

print("=" * 80)
print("fluxWMS.exe 文件分析")
print("=" * 80)

# 基本信息
print(f"\n[文件信息]")
print(f"  路径：{exe_path}")
print(f"  大小：{os.path.getsize(exe_path):,} 字节")
print(f"  修改时间：{os.path.getmtime(exe_path)}")

# 读取文件头（前 512 字节）
with open(exe_path, 'rb') as f:
    header = f.read(512)
    
print(f"\n[文件头分析]")
print(f"  前 4 字节：{header[:4].hex()}")
print(f"  前 2 字节：{header[:2].hex()}")

# 判断文件类型
if header[:2] == b'MZ':
    print(f"  ✓ 这是一个 PE 文件（Windows 可执行文件）")
    
    # 查找 PE 签名位置
    pe_offset = int.from_bytes(header[60:64], 'little')
    print(f"  PE 签名偏移：{pe_offset} (0x{pe_offset:X})")
    
    # 读取 PE 签名
    with open(exe_path, 'rb') as f2:
        f2.seek(pe_offset)
        pe_sig = f2.read(4)
        
    if pe_sig == b'PE\x00\x00':
        print(f"  ✓ PE 签名验证通过")
        
        # 继续读取 COFF 头
        coff_header = f2.read(20)
        machine = int.from_bytes(coff_header[0:2], 'little')
        
        print(f"\n[COFF 头]")
        print(f"  机器类型：0x{machine:04X}")
        
        if machine == 0x14C:
            print(f"  → Intel 80386 (32 位)")
        elif machine == 0x8664:
            print(f"  → AMD x64 (64 位)")
            
elif header[:4] == b'\x50\x4B\x03\x04':
    print(f"  这是一个 ZIP 压缩包（可能是 JAR 或 APK）")
    
elif header[:4] == b'\x7FELF':
    print(f"  这是一个 ELF 文件（Linux 可执行文件）")
    
else:
    print(f"  未知文件格式")

# 搜索文本字符串
print(f"\n[搜索关键字符串]")

search_strings = [
    b'RCTS',
    b'TORCS',
    b'sqlquery',
    b'fluxWmsV3Serv',
    b'HttpClient',
    b'Content-Length',
    b'POST',
]

with open(exe_path, 'rb') as f:
    content = f.read()
    
for search_str in search_strings:
    count = content.count(search_str)
    if count > 0:
        # 找到第一个出现的位置
        first_pos = content.find(search_str)
        print(f"  ✓ '{search_str.decode('utf-8', errors='ignore')}' 出现 {count} 次，首次出现在位置 {first_pos}")

# 查找可能的配置段
print(f"\n[查找配置文件]")

config_patterns = [
    (b'config.json', 'JSON 配置'),
    (b'.properties', 'Java Properties'),
    (b'plugin.xml', 'Eclipse Plugin'),
    (b'META-INF', 'Java Manifest'),
]

for pattern, desc in config_patterns:
    if pattern in content:
        pos = content.find(pattern)
        print(f"  ✓ 发现 {desc}: 位置 {pos}")

print("\n" + "=" * 80)
print("分析完成!")
print("=" * 80)

print(f"\n[结论]")
print(f"  这是一个 Windows PE 可执行文件")
print(f"  可能是一个包装器（wrapper），实际代码在 plugins/ 目录的 JAR 文件中")
print(f"  建议同时分析:")
print(f"    1. fluxWMS.exe (主程序)")
print(f"    2. plugins/*.jar (插件代码)")
print(f"    3. configuration/*.config (配置文件)")
