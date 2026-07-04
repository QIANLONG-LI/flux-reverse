"""
测试加密算法和响应解析
"""

from fluxwms_api_client import FluxWMSEncryption, FluxWMSResponseParser


def test_torcs001_encoding():
    """测试 TORCS001 编码解码"""
    print("=" * 80)
    print("测试 TORCS001 编解码")
    print("=" * 80)
    
    user_id = "020029"
    timestamp = "1775224140451"
    
    # 编码
    encoded = FluxWMSEncryption.encode_torcs001(user_id, timestamp)
    print(f"\n[原始数据]")
    print(f"  user_id: {user_id}")
    print(f"  timestamp: {timestamp}")
    print(f"\n[编码结果]")
    print(f"  {encoded}")
    
    # 解码
    decoded = FluxWMSEncryption.decode_torcs001(encoded)
    print(f"\n[解码结果]")
    print(f"  {decoded}")
    
    # 验证
    if decoded.get('user_id') == user_id and decoded.get('timestamp') == timestamp:
        print("\n[✓] 编解码验证通过!")
    else:
        print("\n[✗] 编解码验证失败!")
    
    print()


def test_response_parsing():
    """测试响应解析"""
    print("=" * 80)
    print("测试响应数据解析")
    print("=" * 80)
    
    # 真实的响应数据 (简化版)
    sample_response = (
        "YESNO$FV$Y$FF$MESSAGETEXT$FV$Get Record Successfully. Return 3 Records.$FF$"
        "ROWCOUNT$FV$3$RR$"
        "COLUMNNAME1$FF$DF01$FF$COLUMNNAME2$FF$DF02$FF$COLUMNNAME3$FF$DF03$FF$O_MAINKEY$RR$"
        "020029$FF$020029$FF$2026-04-03 10$FF$40$FF$1$RR$"
        "021002$FF$021002$FF$2026-04-02 09$FF$48$FF$2$RR$"
        "021003$FF$021003$FF$2026-04-03 12$FF$6$FF$3$RR$"
    )
    
    result = FluxWMSResponseParser.parse(sample_response)
    
    print(f"\n[解析结果]")
    print(f"  成功：{result['success']}")
    print(f"  消息：{result['message']}")
    print(f"  记录数：{result['row_count']}")
    print(f"  列名：{result['columns']}")
    print(f"  数据条数：{len(result['data'])}")
    
    print(f"\n[数据预览]")
    for i, row in enumerate(result['data'], 1):
        print(f"  {i}. {row}")
    
    if result['success'] and len(result['data']) == 3:
        print("\n[✓] 响应解析验证通过!")
    else:
        print("\n[✗] 响应解析验证失败!")
    
    print()


def test_md5_generation():
    """测试 MD5 签名生成"""
    print("=" * 80)
    print("测试 MD5 签名生成")
    print("=" * 80)
    
    timestamp = "1775224140451"
    user_id = "020029"
    
    print(f"\n[输入]")
    print(f"  timestamp: {timestamp}")
    print(f"  user_id: {user_id}")
    
    # 测试不同组合
    import hashlib
    
    sign1 = hashlib.md5(timestamp.encode()).hexdigest()
    sign2 = hashlib.md5(f"{timestamp}{user_id}".encode()).hexdigest()
    sign3 = hashlib.md5(f"{user_id}{timestamp}".encode()).hexdigest()
    
    print(f"\n[MD5 结果]")
    print(f"  选项 1 (仅时间戳): {sign1}")
    print(f"  选项 2 (时间戳 + 用户 ID): {sign2}")
    print(f"  选项 3 (用户 ID+ 时间戳): {sign3}")
    
    # 从抓包数据获取真实值进行对比
    real_sign = "fe3b2ccfe867f1735d12610dbd7b6de9"
    print(f"\n[抓包真实值]")
    print(f"  {real_sign}")
    
    if sign1 == real_sign:
        print("\n[✓] 选项 1 正确!")
    elif sign2 == real_sign:
        print("\n[✓] 选项 2 正确!")
    elif sign3 == real_sign:
        print("\n[✓] 选项 3 正确!")
    else:
        print("\n[?] 需要进一步分析真实算法")
    
    print()


if __name__ == '__main__':
    print("\n" + "=" * 80)
    print("fluxWMS API 加密与解析测试")
    print("=" * 80 + "\n")
    
    # 运行所有测试
    test_torcs001_encoding()
    test_response_parsing()
    test_md5_generation()
    
    print("=" * 80)
    print("测试完成!")
    print("=" * 80)
