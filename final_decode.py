"""
最终解码 TORCS001 - 发现真实内容
"""
import base64

# 原始的 Base64 编码
encoded = "MzQzODJjMzUzMDJjMzQzODJjMzQzODJjMzUzMDJjMzUzNzJjMzkzNTJjMzkzNTJjMzkzNTJjMzkzNTJjMzkzNTJjMzQzOTJjMzUzNTJjMzUzNTJjMzUzMzJjMzUzMDJjMzUzMDJjMzQzOTJjMzUzMTJjMzUzMjJjMzUzMzJjMzUzMDJjMzUzNDJjMzUzMQ=="

print("=" * 80)
print("TORCS001 最终解码")
print("=" * 80)
print()

# 步骤 1: Base64 解码 → 得到十六进制字符串
hex_string = base64.b64decode(encoded).decode('utf-8')
print(f"[1] Base64 解码：{hex_string}")

# 步骤 2: 十六进制转字节
bytes_data = bytes.fromhex(hex_string)
print(f"[2] 十六进制转字节：{bytes_data}")

# 步骤 3: 字节转 ASCII 字符串（这是第一层）
ascii_string = bytes_data.decode('utf-8')
print(f"[3] ASCII 解码（第一层）: {ascii_string}")

# 步骤 4: 发现这是逗号分隔的 ASCII 码
ascii_codes = ascii_string.split(',')
print(f"[4] 分割为 ASCII 码：{ascii_codes}")

# 步骤 5: 将 ASCII 码转换为字符
final_text = ''.join(chr(int(code)) for code in ascii_codes if code)
print(f"[5] 最终解码结果：{final_text}")

print("\n" + "=" * 80)
print("结论:")
print("=" * 80)
print(f"TORCS001 = {final_text}")
print()
print("解码过程:")
print("  原始数据 → Base64 解码 → 十六进制解析 → ASCII 字符串 → 逗号分割 → ASCII 码转字符")
print()
print("这是一个双重编码！")
print("  第一重：Base64")
print("  第二重：ASCII 码的十进制表示，用逗号分隔")
