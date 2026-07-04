# -*- coding: utf-8 -*-
"""
RCTS004 破解分析脚本
目标：找出 RCTS004 的生成规律
"""

from rcts_encoder import to_utf8_byte_string_x20, from_utf8_byte_string_x20


def analyze_rcts004_pattern():
    """分析 RCTS004 的模式"""
    print("=" * 60)
    print("RCTS004 编码模式分析")
    print("=" * 60)
    
    # 从真实抓包获取的 RCTS004（已 URL 解码）
    rcts004_encoded = "-57,-108,-94,-101,-94,-92,-109,-57,-59,39,104,127,38,108,84,40,82,82,-59,-57,-122,-140,-57,-92,-104,-101,-110,-102,-103,-103,-90,-102,-94,-74,-69,-59,39,104,127,38,108,84,40,82,82,-59,-57,-122,-140,-57,-93,-95,-73,-74,-69,-59,39,104,127,38,108,84,38,117,86,35,117,88,-59,-57,-122,-140,-57,-92,-104,-101,-110,-102,-103,-103,-90,-102,-94,-75,-69,-59,39,104,127,38,108,84,38,117,86,35,117,88,-59,-57,-122,-140,-57,-93,-95,-73,-75,-69,-59,39,104,127,38,108,84,40,81,86,38,119,92,-59,-57,-122,-140,-57,-92,-104,-101,-110,-102,-103,-103,-90,-102,-94,-76,-69,-59,39,104,127,38,108,84,40,81,86,38,119,92,-59,-57,-122,-140,-57,-93,-95,-73,-76,-69,-59,36,105,135,37,94,91,38,119,92,-59,-57,-122,-140,-57,-92,-104,-101,-110,-102,-103,-103,-90,-102,-94,-77,-69,-59,36,105,135,37,94,91,38,119,92,-59,-57,-122,-140,-57,-93,-95,-73,-77,-69,-59,39,121,139,37,131,128,-59,-57,-122,-140,-57,-92,-104,-101,-110,-102,-103,-103,-90,-102,-94,-78,-69,-59,39,121,139,37,131,128,-59,-57,-122,-140,-57,-93,-95,-73,-78,-69,-59,40,81,121,39,82,121,-59,-57,-122,-140,-57,-92,-104,-101,-110,-102,-103,-103,-90,-102,-94,-79,-69,-59,40,81,121,39,82,121,-59,-57,-122,-140,-57,-93,-95,-73,-79,-57,-95,-107,-104,-102,-57,-111,-120,39,104,127,38,108,84,37,81,99,38,119,132,-74,-57,-144,-129,-126,-139,-126,-57,-74,-86,-74,-57,-90,-103,-93,-57,-59,39,104,127,38,108,84,38,117,86,35,117,88,-59,-57,-87,-86,-57,-57,-64,-75,-73,-75,-79,-70,-73,-77,-70,-73,-76,-64,-57,-57,-57,-57,-61,-60,-74,-61,-60,-74,-73,-73,-61,-60,-92,-104,-101,-110,-102,-103,-103,-90,-102,-94,-74,-61,-60,-92,-104,-101,-110,-102,-103,-103,-90,-102,-94,-74,-61,-60,6799"
    
    # 转换为列表
    encoded_list = [int(x) for x in rcts004_encoded.split(',')]
    
    # 最后一个是校验和
    checksum = encoded_list[-1]
    data_bytes = encoded_list[:-1]
    
    print(f"\n原始数据:")
    print(f"  总长度：{len(encoded_list)} 个数字")
    print(f"  校验和：{checksum}")
    print(f"  数据长度：{len(data_bytes)} 个字节")
    
    # 尝试反向解码
    print(f"\n尝试反向解码...")
    
    # 方法 1: 直接使用解码函数
    try:
        decoded = from_utf8_byte_string_x20(rcts004_encoded)
        print(f"  解码结果：{decoded}")
    except Exception as e:
        print(f"  直接解码失败：{e}")
    
    # 方法 2: 手动逆向
    print(f"\n手动逆向分析:")
    decoded_chars = []
    
    for i, byte_val in enumerate(data_bytes):
        # 逆向编码公式
        # if original >= 0: encoded = -(original + 25)
        # else: encoded = -(original - 12)
        
        # 所以：
        # if encoded < 0: 
        #   if encoded = -(x + 25) → x = -encoded - 25 (当 x >= 0)
        #   elif encoded = -(x - 12) → x = -encoded + 12 (当 x < 0)
        
        if byte_val < 0:
            # 可能是正数编码或负数编码
            original_positive = -byte_val - 25
            original_negative = -byte_val + 12
            
            # 判断哪个在合理范围内
            if 0 <= original_positive <= 127:
                decoded_chars.append((chr(original_positive), f'P:{original_positive}'))
            elif -128 <= original_negative < 0:
                decoded_chars.append((chr(original_negative & 0xFF), f'N:{original_negative}'))
            else:
                decoded_chars.append(('?', f'U:{byte_val}'))
        else:
            # 正数，可能是 ASCII 码
            decoded_chars.append((chr(byte_val), f'A:{byte_val}'))
    
    # 显示前 50 个字符
    print(f"\n前 50 个字符解码:")
    for i, (char, info) in enumerate(decoded_chars[:50]):
        print(f"  {i}: '{char}' ({info})")
    
    # 统计模式
    print(f"\n字符类型统计:")
    type_count = {}
    for char, info in decoded_chars:
        type_name = info.split(':')[0]
        type_count[type_name] = type_count.get(type_name, 0) + 1
    
    for type_name, count in sorted(type_count.items()):
        print(f"  {type_name}: {count} 个")
    
    return decoded_chars


def test_simple_sql_encoding():
    """测试简单 SQL 的编码"""
    print("\n" + "=" * 60)
    print("简单 SQL 编码测试")
    print("=" * 60)
    
    # 测试几个简单的 SQL
    test_sqls = [
        "SELECT * FROM dual",
        "SELECT 1",
        "SYSDATE",
    ]
    
    for sql in test_sqls:
        print(f"\nSQL: {sql}")
        encoded = to_utf8_byte_string_x20(sql)
        print(f"  编码后：{encoded}")
        
        # 计算长度
        parts = encoded.split(',')
        print(f"  长度：{len(parts)} 个数字")


if __name__ == '__main__':
    analyze_rcts004_pattern()
    test_simple_sql_encoding()
    
    print("\n" + "=" * 60)
    print("分析完成！")
    print("=" * 60)
