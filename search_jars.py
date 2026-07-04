"""
在 plugins 目录中搜索包含关键字符串的 JAR 文件
"""

import os
import zipfile

plugins_dir = r"D:\桌面\WMS_CLIENT_V431-天津 新\plugins"

print("=" * 80)
print("搜索 JAR 文件中的关键代码")
print("=" * 80)

# 关键字符串
search_terms = [
    b'RCTS',
    b'TORCS',
    b'sqlquery', 
    b'fluxWmsV3Serv',
    b'ReqVar',
]

# 找到所有 JAR 文件
jar_files = []
for root, dirs, files in os.walk(plugins_dir):
    for file in files:
        if file.endswith('.jar'):
            jar_files.append(os.path.join(root, file))

print(f"\n找到 {len(jar_files)} 个 JAR 文件\n")

# 搜索每个 JAR 文件
results = {}

for jar_path in jar_files:
    try:
        with zipfile.ZipFile(jar_path, 'r') as jar:
            jar_name = os.path.basename(jar_path)
            
            # 列出所有 class 文件
            class_files = [f for f in jar.namelist() if f.endswith('.class')]
            
            for search_term in search_terms:
                for class_file in class_files:
                    try:
                        content = jar.read(class_file)
                        if search_term in content:
                            key = search_term.decode('utf-8', errors='ignore')
                            if key not in results:
                                results[key] = []
                            results[key].append((jar_name, class_file))
                    except:
                        continue
    except Exception as e:
        continue

# 显示结果
print("[搜索结果]\n")

for term, files in results.items():
    print(f"{term}:")
    for jar_name, class_file in files[:5]:  # 只显示前 5 个
        print(f"  📦 {jar_name}")
        print(f"     └─ {class_file}")
    if len(files) > 5:
        print(f"  ... 还有 {len(files) - 5} 个文件")
    print()

if not results:
    print("  未在 JAR 文件中找到明文关键字符串")
    print("  可能在 native 库中，或被混淆了")

print("\n" + "=" * 80)
print("建议:")
print("=" * 80)
print("""
1. 用 dnSpy 打开 fluxWMS.exe
2. 搜索以下类名（如果找到了）:
   - 包含 "sql" 的类
   - 包含 "http" 的类  
   - 包含 "query" 的类
   
3. 重点检查这些插件:
   - com.flux.wms.common (基础功能)
   - com.flux.wms.report (报表查询)
   - com.flux.wms.base (基础服务)
""")
