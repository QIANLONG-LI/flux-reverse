"""
分析用户提供的真实抓包样本
目标：找出 RCTS 参数的编码规律
"""

from urllib.parse import unquote

# 样本数据（从用户提供的抓包中提取）
sample_rcts004 = "-57%2C-108%2C-94%2C-101%2C-94%2C-92%2C-109%2C-57%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C40%2C82%2C82%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-74%2C-69%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C40%2C82%2C82%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-74%2C-69%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C38%2C117%2C86%2C35%2C117%2C88%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-75%2C-69%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C38%2C117%2C86%2C35%2C117%2C88%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-75%2C-69%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C40%2C81%2C86%2C38%2C119%2C92%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-76%2C-69%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C40%2C81%2C86%2C38%2C119%2C92%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-76%2C-69%2C-59%2C36%2C105%2C135%2C37%2C94%2C91%2C38%2C119%2C92%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-77%2C-69%2C-59%2C36%2C105%2C135%2C37%2C94%2C91%2C38%2C119%2C92%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-77%2C-69%2C-59%2C39%2C121%2C139%2C37%2C131%2C128%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-78%2C-69%2C-59%2C39%2C121%2C139%2C37%2C131%2C128%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-78%2C-69%2C-59%2C40%2C81%2C121%2C39%2C82%2C121%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-79%2C-69%2C-59%2C40%2C81%2C121%2C39%2C82%2C121%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-79%2C-57%2C-95%2C-107%2C-104%2C-102%2C-57%2C-111%2C-120%2C39%2C104%2C127%2C38%2C108%2C84%2C37%2C81%2C99%2C38%2C119%2C132%2C-74%2C-57%2C-144%2C-129%2C-126%2C-139%2C-126%2C-57%2C-74%2C-86%2C-74%2C-57%2C-90%2C-103%2C-93%2C-57%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C38%2C117%2C86%2C35%2C117%2C88%2C-59%2C-57%2C-87%2C-86%2C-57%2C-57%2C-64%2C-75%2C-73%2C-75%2C-79%2C-70%2C-73%2C-77%2C-70%2C-73%2C-75%2C-64%2C-57%2C-57%2C-57%2C-57%2C-61%2C-60%2C-74%2C-61%2C-60%2C-74%2C-73%2C-73%2C-61%2C-60%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-74%2C-61%2C-60%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-74%2C-61%2C-60%2C6798"

print("=" * 80)
print("RCTS004 样本分析")
print("=" * 80)

# URL 解码
decoded = unquote(sample_rcts004)
print(f"\n[1] URL 解码后长度：{len(decoded)}")

# 分割为数字列表
numbers = [int(x) for x in decoded.split(',')]
print(f"[2] 数字个数：{len(numbers)}")
print(f"[3] 数字范围：[{min(numbers)}, {max(numbers)}]")
print(f"[4] 唯一值数量：{len(set(numbers))}")

# 统计特征
print("\n[5] 数字分布统计:")
positive = sum(1 for n in numbers if n >= 0)
negative = sum(1 for n in numbers if n < 0)
print(f"    正数：{positive} ({positive/len(numbers)*100:.1f}%)")
print(f"    负数：{negative} ({negative/len(numbers)*100:.1f}%)")

# 查找重复模式
print("\n[6] 查找重复模式:")
patterns = {}
pattern_length = 4  # 检查 4 个数字的模式
for i in range(len(numbers) - pattern_length):
    pattern = tuple(numbers[i:i+pattern_length])
    if pattern not in patterns:
        patterns[pattern] = []
    patterns[pattern].append(i)

# 找出重复 3 次以上的模式
repeating_patterns = [(k, v) for k, v in patterns.items() if len(v) >= 3]
print(f"    找到 {len(repeating_patterns)} 个重复模式（出现>=3 次）")

if repeating_patterns:
    print("\n[7] 最常见的重复模式:")
    # 按出现次数排序
    repeating_patterns.sort(key=lambda x: len(x[1]), reverse=True)
    
    for i, (pattern, positions) in enumerate(repeating_patterns[:5], 1):
        print(f"    模式{i}: {pattern}")
        print(f"      出现次数：{len(positions)}")
        print(f"      位置：{positions[:5]}...")  # 只显示前 5 个位置

# 尝试解码
print("\n[8] 尝试解码假设:")
print("    假设 1: XOR 加密")
print("      尝试常见密钥...")

# 测试 XOR 解密
test_key = 128  # 常见的 XOR 密钥
decrypted_xor = [n ^ test_key for n in numbers[:20]]
print(f"      XOR with {test_key}: {decrypted_xor}")
print(f"      ASCII: {''.join(chr(c) if 32 <= c < 127 else '?' for c in decrypted_xor)}")

# 测试简单的位移
print("\n    假设 2: 位移加密")
test_shift = 128
decrypted_shift = [n + test_shift for n in numbers[:20]]
print(f"      +{test_shift}: {decrypted_shift}")
print(f"      ASCII: {''.join(chr(c) if 32 <= c < 127 else '?' for c in decrypted_shift)}")

# 分析响应数据，看看查询的是什么
print("\n" + "=" * 80)
print("响应数据分析:")
print("=" * 80)

response_sample = """YESNO$FV$Y$FF$MESSAGETEXT$FV$Get Record Successfully. Return 100 Records.$FF$ROWCOUNT$FV$100$RR$
COLUMNNAME1$FF$DF01$FF$COLUMNNAME2$FF$DF02$FF$COLUMNNAME3$FF$DF03$FF$COLUMNNAME4$FF$DF04$FF$
COLUMNNAME5$FF$DF05$FF$COLUMNNAME6$FF$DF06$FF$O_MAINKEY$RR$
020029$FF$020029$FF$2026-04-03 10$FF$2026-04-03 10$FF$40$FF$40$FF$1$FF$1$FF$KJ$FF$KJ$FF$KJWMS$FF$KJWMS$FF$1$RR$"""

print("\n[响应结构]")
print("  - 成功标志：YES")
print("  - 消息：Get Record Successfully. Return 100 Records.")
print("  - 记录数：100")
print("  - 列名：DF01, DF02, DF03, DF04, DF05, DF06, O_MAINKEY")

print("\n[数据示例]")
print("  第 1 条：020029 | 020029 | 2026-04-03 10 | 40 | 1 | KJ | KJWMS")
print("  含义：仓库代码 | 仓库代码 | 日期时间 | 数量 | 序号 | 短代码 | 仓库名称")

print("\n[推测]")
print("  - 这是一个库存或入库查询")
print("  - 查询了 100 条记录")
print("  - 包含多个仓库的数据 (KJWMS, SHWMS)")
print("  - 时间范围：2026-04-02 到 2026-04-03")

print("\n" + "=" * 80)
print("下一步需要:")
print("=" * 80)
print("1. 提供另一个不同条件的样本（如改变日期或仓库）")
print("2. 对比两个样本，找出变化的部分")
print("3. 确定哪些数字对应查询条件")
print("4. 破解完整的加密算法")
