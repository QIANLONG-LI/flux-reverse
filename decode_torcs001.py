"""
深度解码 TORCS001
"""
import base64

# 原始的 Base64 编码
encoded = "MzQzODJjMzUzMDJjMzQzODJjMzQzODJjMzUzMDJjMzUzNzJjMzkzNTJjMzkzNTJjMzkzNTJjMzkzNTJjMzkzNTJjMzQzOTJjMzUzNTJjMzUzNTJjMzUzMzJjMzUzMDJjMzUzMDJjMzQzOTJjMzUzMTJjMzUzMjJjMzUzMzJjMzUzMDJjMzUzNDJjMzUzMQ=="

print("=" * 80)
print("TORCS001 深度解码")
print("=" * 80)
print()

# 步骤 1: Base64 解码
step1 = base64.b64decode(encoded).decode('utf-8')
print(f"[步骤 1] Base64 解码:")
print(f"    结果：{step1}")
print()

# 步骤 2: 检查是否是十六进制
if all(c in '0123456789abcdefABCDEF' for c in step1):
    print(f"[步骤 2] 确认为十六进制字符串")
    
    # 尝试转换为字节
    try:
        bytes_data = bytes.fromhex(step1)
        print(f"    字节数：{len(bytes_data)}")
        print(f"    字节：{bytes_data}")
        
        # 步骤 3: 尝试 UTF-8 解码
        try:
            text = bytes_data.decode('utf-8')
            print(f"\n[步骤 3] UTF-8 解码成功:")
            print(f"    原文：{text}")
        except Exception as e:
            print(f"\n[步骤 3] UTF-8 解码失败：{e}")
            
            # 尝试 ASCII
            try:
                text = bytes_data.decode('ascii')
                print(f"\n[步骤 3] ASCII 解码成功:")
                print(f"    原文：{text}")
            except Exception as e2:
                print(f"\n[步骤 3] ASCII 解码也失败：{e2}")
                
    except Exception as e:
        print(f"[步骤 2] 转换失败：{e}")
else:
    print(f"[步骤 2] 不是纯十六进制字符串")
    print(f"    包含字符：{set(step1)}")

print("\n" + "=" * 80)

# 另一种可能：直接是逗号分隔的数字
if ',' in step1:
    print("\n[替代方案] 可能是逗号分隔的数字")
    parts = step1.split(',')
    print(f"    分段数：{len(parts)}")
    print(f"    数字：{parts[:10]}...")  # 显示前 10 个
    
    try:
        numbers = [int(p) for p in parts if p]
        print(f"    范围：{min(numbers)} ~ {max(numbers)}")
        
        # 转换为字符
        chars = [chr(n) for n in numbers if 0 <= n <= 65535]
        text = ''.join(chars)
        print(f"    字符：{text}")
    except:
        pass
