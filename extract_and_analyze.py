"""
提取并分析 ibmabc.jar 中的关键类
"""

import zipfile
import os

jar_path = r"D:\桌面\WMS_CLIENT_V431-天津 新\plugins\com.ibm.common.abc_3.0.0\ibmabc.jar"
output_dir = r"D:\桌面\富勒抓包项目\extracted_classes"

print("=" * 80)
print("提取 ibmabc.jar 关键类")
print("=" * 80)

# 创建输出目录
os.makedirs(output_dir, exist_ok=True)

# 打开 JAR 文件
with zipfile.ZipFile(jar_path, 'r') as jar:
    # 列出所有 class 文件
    all_files = jar.namelist()
    
    # 关键类
    key_classes = [
        'sh/cn/com/flux/client/server/HttpClientManager.class',
        'sh/cn/com/flux/client/server/HttpClientManager2.class',
        'sh/cn/com/flux/client/constant/RCHCValue.class',
        'sh/cn/com/flux/client/fldialog/AuthInfoManager.class',
    ]
    
    print(f"\n[找到 {len(all_files)} 个文件]\n")
    
    # 提取关键类
    print("[提取关键类]")
    for class_path in key_classes:
        if class_path in all_files:
            # 创建目录
            output_path = os.path.join(output_dir, class_path.replace('/', '\\'))
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            # 提取文件
            content = jar.read(class_path)
            with open(output_path, 'wb') as f:
                f.write(content)
                
            print(f"  ✓ 已提取：{class_path}")
            print(f"    → {output_path}")
        else:
            print(f"  ✗ 未找到：{class_path}")
    
    # 查找所有包含 "RCTS" 或 "TORCS" 的类
    print(f"\n[搜索包含关键字符串的类]")
    
    search_terms = [b'RCTS', b'TORCS', b'sqlquery', b'fluxWmsV3Serv']
    
    for search_term in search_terms:
        print(f"\n  搜索 '{search_term.decode()}':")
        
        for file_name in all_files:
            if file_name.endswith('.class'):
                try:
                    content = jar.read(file_name)
                    if search_term in content:
                        print(f"    ✓ {file_name}")
                        
                        # 也提取这个文件
                        output_path = os.path.join(output_dir, file_name.replace('/', '\\'))
                        os.makedirs(os.path.dirname(output_path), exist_ok=True)
                        with open(output_path, 'wb') as f:
                            f.write(content)
                except:
                    continue

print("\n" + "=" * 80)
print("提取完成!")
print("=" * 80)
print(f"\n输出目录：{output_dir}")
print("\n下一步:")
print("  1. 用 dnSpy 打开提取的 .class 文件")
print("  2. 或用在线工具反编译：http://www.javadecompilers.com/")
print("  3. 查看 HttpClientManager 的源码")
