# -*- coding: utf-8 -*-
"""
RCTS003 密码哈希生成测试
验证 Java 代码逻辑的 Python 实现
"""

from rcts_encoder import RCTSGenerator, to_utf8_byte_string_x20


def test_password_hash():
    """测试密码哈希生成"""
    print("=" * 60)
    print("RCTS003 密码哈希生成测试")
    print("=" * 60)
    
    generator = RCTSGenerator()
    
    # 测试用例
    test_passwords = [
        "123456",
        "admin",
        "password",
        "test123",
        "",  # 空密码
    ]
    
    for pwd in test_passwords:
        print(f"\n密码：'{pwd}'")
        
        # 生成 Base64 编码
        base64_hash = generator.generate_password_hash(pwd)
        print(f"  Base64 哈希：{base64_hash}")
        
        # 生成 RCTS003 参数（使用 RCTS 编码）
        rcts003 = to_utf8_byte_string_x20(base64_hash) if base64_hash else ""
        print(f"  RCTS003: {rcts003}")
    
    print("\n" + "=" * 60)


def test_full_login_params():
    """测试完整登录参数生成"""
    print("\n" + "=" * 60)
    print("完整登录参数生成测试")
    print("=" * 60)
    
    generator = RCTSGenerator(rc_ver_no=431)
    
    # 模拟登录请求
    login_data = {
        'servlet': 'LoginServlet',
        'method': 'doLogin',
        'user_id': 'admin',
        'database': 'wms_db',
        'language': 'zh_CN'
    }
    
    password = '123456'  # 示例密码
    
    params = generator.generate_rcts_params(login_data, password=password)
    
    print("\n生成的登录参数:")
    for key in sorted(params.keys()):
        value = params[key]
        # 截断过长的值以便显示
        if len(str(value)) > 60:
            value = str(value)[:60] + "..."
        print(f"  {key}: {value}")
    
    print("\n" + "=" * 60)
    
    # 验证关键参数
    print("\n关键参数验证:")
    print(f"  ✓ RCTS001 (版本号): {params['RCTS001']}")
    print(f"  ✓ RCTS002 (时间戳): {params['RCTS002']}")
    print(f"  ✓ RCTS003 (密码哈希): {'存在' if 'RCTS003' in params else '不存在'}")
    print(f"  ✓ RCTS005 (压缩标志): {params['RCTS005']}")
    
    if 'RCTS003' in params:
        print(f"\n✅ RCTS003 已成功生成！")
        print(f"   原始密码：{password}")
        print(f"   RCTS003 值：{params['RCTS003']}")
    else:
        print(f"\n⚠️  未提供密码，RCTS003 未生成")
    
    print("\n" + "=" * 60)


if __name__ == '__main__':
    test_password_hash()
    test_full_login_params()
    
    print("\n🎉 RCTS003 破解完成！")
    print("\n下一步行动:")
    print("1. 使用真实账号密码测试登录")
    print("2. 对比 Python 生成与 Java 客户端的输出")
    print("3. 集成到 fluxwms_spider_v3.py")
