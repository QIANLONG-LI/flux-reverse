"""
使用 Python 库反编译 Java class 文件
"""

import os
import sys

# 尝试安装和使用 javalang
try:
    import javalang
    print("✓ javalang 已安装")
except ImportError:
    print("✗ javalang 未安装，正在安装...")
    os.system('pip install javalang')
    import javalang

# 要反编译的文件
class_files = [
    r"D:\桌面\富勒抓包项目\extracted_classes\sh\cn\com\flux\client\server\HttpClientManager.class",
    r"D:\桌面\富勒抓包项目\extracted_classes\sh\cn\com\flux\client\constant\RCHCValue.class",
]

print("=" * 80)
print("反编译 Java class 文件")
print("=" * 80)

for class_path in class_files:
    if not os.path.exists(class_path):
        print(f"\n✗ 文件不存在：{class_path}")
        continue
        
    print(f"\n[处理 {os.path.basename(class_path)}]")
    
    try:
        # 读取 class 文件
        with open(class_path, 'rb') as f:
            class_bytes = f.read()
            
        # 解析 class 文件
        try:
            tree = javalang.parse.parse(class_bytes)
            
            print(f"  ✓ 解析成功")
            
            # 输出基本信息
            if hasattr(tree, 'name'):
                print(f"  类名：{tree.name}")
                
            # 查找字段
            if hasattr(tree, 'fields'):
                print(f"\n  [字段列表]")
                for field in tree.fields:
                    print(f"    - {field.name}")
                    
                    # 如果有初始值
                    if hasattr(field.initializer) and field.initializer:
                        value = field.initializer
                        if hasattr(value, 'value'):
                            print(f"      = {value.value}")
                            
            # 查找方法
            if hasattr(tree, 'methods'):
                print(f"\n  [方法列表]")
                for method in tree.methods:
                    print(f"    + {method.name}(...)")
                    
        except Exception as e:
            print(f"  ✗ javalang 解析失败：{e}")
            print(f"  → 尝试其他方法...")
            
    except Exception as e:
        print(f"  ✗ 读取失败：{e}")

print("\n" + "=" * 80)
print("替代方案")
print("=" * 80)
print("""
由于 javalang 只能解析不能完美反编译，推荐使用在线工具：

1. http://www.javadecompilers.com/ (推荐)
2. https://www.decompiler.com/
3. http://www.decompile.com/

或者下载 standalone 的 Java 反编译器：
- JD-GUI: http://java-decompiler.github.io/
- CFR: https://www.benf.org/other/cfr/
- Procyon: https://bitbucket.org/mstrobel/procyon/

建议直接使用在线工具，最简单快速！
""")
