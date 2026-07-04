"""
解码 RCTS004 样本，查看原始 SQL 内容
"""

from urllib.parse import unquote

# 样本 1: 2 天数据 (04-02 ~ 04-03)
sample1 = "-57%2C-108%2C-94%2C-101%2C-94%2C-92%2C-109%2C-57%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C40%2C82%2C82%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-74%2C-69%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C40%2C82%2C82%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-74%2C-69%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C38%2C117%2C86%2C35%2C117%2C88%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-75%2C-69%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C38%2C117%2C86%2C35%2C117%2C88%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-75%2C-69%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C40%2C81%2C86%2C38%2C119%2C92%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-76%2C-69%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C40%2C81%2C86%2C38%2C119%2C92%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-76%2C-69%2C-59%2C36%2C105%2C135%2C37%2C94%2C91%2C38%2C119%2C92%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-77%2C-69%2C-59%2C36%2C105%2C135%2C37%2C94%2C91%2C38%2C119%2C92%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-77%2C-69%2C-59%2C39%2C121%2C139%2C37%2C131%2C128%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-78%2C-69%2C-59%2C39%2C121%2C139%2C37%2C131%2C128%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-78%2C-69%2C-59%2C40%2C81%2C121%2C39%2C82%2C121%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-79%2C-69%2C-59%2C40%2C81%2C121%2C39%2C82%2C121%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-79%2C-57%2C-95%2C-107%2C-104%2C-102%2C-57%2C-111%2C-120%2C39%2C104%2C127%2C38%2C108%2C84%2C37%2C81%2C99%2C38%2C119%2C132%2C-74%2C-57%2C-144%2C-129%2C-126%2C-139%2C-126%2C-57%2C-74%2C-86%2C-74%2C-57%2C-90%2C-103%2C-93%2C-57%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C38%2C117%2C86%2C35%2C117%2C88%2C-59%2C-57%2C-87%2C-86%2C-57%2C-57%2C-64%2C-75%2C-73%2C-75%2C-79%2C-70%2C-73%2C-77%2C-70%2C-73%2C-75%2C-64%2C-57%2C-57%2C-57%2C-57%2C-61%2C-60%2C-74%2C-61%2C-60%2C-74%2C-73%2C-73%2C-61%2C-60%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-74%2C-61%2C-60%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-74%2C-61%2C-60%2C6798"

print("=" * 80)
print("RCTS004 解码分析")
print("=" * 80)

# URL 解码
decoded = unquote(sample1)

print(f"\n[URL 解码后]")
print(f"长度：{len(decoded)}")
print(f"前 200 个字符:\n{decoded[:200]}")

# 分割为数字列表
numbers = [int(x) for x in decoded.split(',')]

print(f"\n[数字数组分析]")
print(f"数字个数：{len(numbers)}")
print(f"数字范围：[{min(numbers)}, {max(numbers)}]")
print(f"唯一值数量：{len(set(numbers))}")

# 尝试不同的解码方式
print(f"\n[尝试不同的解码方式]")

# 方式 1: 直接转为字节（如果是 ASCII）
print(f"\n方式 1: 转为 ASCII 字符")
try:
    # 只转换正数
    positive_nums = [n for n in numbers if 0 <= n <= 127]
    if len(positive_nums) > 0:
        ascii_chars = [chr(n) for n in positive_nums if 0 <= n <= 127]
        print(f"  正数部分：{''.join(ascii_chars[:100])}...")
except Exception as e:
    print(f"  失败：{e}")

# 方式 2: 检查是否是字节数组的十进制表示
print(f"\n方式 2: 检查字节模式")
# 将负数转为无符号字节
unsigned_bytes = [(n + 256) % 256 for n in numbers]
print(f"  转无符号字节：{unsigned_bytes[:20]}...")

# 尝试转为字节
try:
    byte_data = bytes(unsigned_bytes)
    print(f"  字节长度：{len(byte_data)}")
    
    # 尝试 UTF-8 解码
    try:
        utf8_str = byte_data.decode('utf-8')
        print(f"  UTF-8 解码：{utf8_str[:100]}...")
    except:
        print(f"  UTF-8 解码失败")
    
    # 尝试 GBK 解码
    try:
        gbk_str = byte_data.decode('gbk')
        print(f"  GBK 解码：{gbk_str[:100]}...")
    except:
        print(f"  GBK 解码失败")
        
except Exception as e:
    print(f"  字节转换失败：{e}")

# 方式 3: 查找规律
print(f"\n方式 3: 查找重复模式")
patterns = {}
for i in range(len(numbers) - 3):
    pattern = tuple(numbers[i:i+4])
    if pattern not in patterns:
        patterns[pattern] = []
    patterns[pattern].append(i)

# 找出重复出现的模式
repeating = {k: v for k, v in patterns.items() if len(v) > 1}
print(f"  重复模式数量：{len(repeating)}")

if repeating:
    print(f"\n  最常见的重复模式:")
    sorted_patterns = sorted(repeating.items(), key=lambda x: len(x[1]), reverse=True)[:5]
    for i, (pattern, positions) in enumerate(sorted_patterns, 1):
        print(f"    模式{i}: {pattern} 出现 {len(positions)} 次，位置：{positions[:5]}")

# 方式 4: 检查特殊位置
print(f"\n方式 4: 特殊位置分析")
print(f"  开头 10 个：{numbers[:10]}")
print(f"  结尾 10 个：{numbers[-10:]}")
print(f"  最后 1 个 (校验和): {numbers[-1]}")

# 方式 5: 尝试 XOR 解密
print(f"\n方式 5: 尝试 XOR 解密")
xor_key = 0xFF  # 常见的 XOR 密钥
xored = [n ^ xor_key for n in numbers[:50]]
print(f"  XOR 0xFF: {xored}")

print("\n" + "=" * 80)
print("结论:")
print("=" * 80)
print("""
根据分析结果:
1. 这不是普通的 SQL 语句明文
2. 看起来像是某种编码后的字节数组
3. 有大量重复模式，可能是分隔符或固定结构
4. 负数很多，说明不是简单的 ASCII

可能的编码方式:
- 自定义的字节映射表
- XOR + Base64 的组合
- 或者是 SQL 的二进制序列化格式

需要更多线索来破解具体的编码规则!
""")
