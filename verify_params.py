"""
验证 TORCS 参数生成并输出调试信息
"""

from fluxwms_api_client import FluxWMSEncryption
import time

print("=" * 80)
print("验证 TORCS 参数生成")
print("=" * 80)
print()

# 使用配置文件中的用户 ID
user_id = "020029"
timestamp = str(int(time.time() * 1000))

print(f"[调试信息]")
print(f"  当前时间戳：{timestamp}")
print(f"  用户 ID: {user_id}")
print()

# 生成 TORCS001
torcs001 = FluxWMSEncryption.encode_torcs001(user_id, timestamp)
print(f"[生成的 TORCS001]")
print(f"  {torcs001}")
print()

# 生成 TORCS002
torcs002 = timestamp
print(f"[生成的 TORCS002]")
print(f"  {torcs002}")
print()

# 生成 TORCS003
torcs003 = FluxWMSEncryption.generate_torcs003(timestamp, user_id)
print(f"[生成的 TORCS003]")
print(f"  {torcs003}")
print()

# 解码验证
decoded = FluxWMSEncryption.decode_torcs001(torcs001)
print(f"[TORCS001 解码验证]")
print(f"  {decoded}")
print()

# 对比配置文件中的值
print("[配置文件中保存的值 (可能已过期)]")
print(f"  TORCS001: MzQzODJjMzUzMDJjMzQzODJj...")
print(f"  TORCS002: 1775224140451")
print(f"  TORCS003: fe3b2ccfe867f1735d12610dbd7b6de9")
print()

print("=" * 80)
print("说明:")
print("  1. TORCS 参数每次请求都会自动生成，无需手动更新")
print("  2. RCTS004 必须从 Wireshark 复制最新值")
print("  3. HTTP 500 错误通常是因为 RCTS004 过期")
print()
print("下一步操作:")
print("  1. 打开 fluxWMS 客户端重新执行查询")
print("  2. 同时用 Wireshark 抓包")
print("  3. 复制最新的 RCTS004 到 config.json")
print("  4. 再次运行脚本")
print("=" * 80)
