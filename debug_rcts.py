# -*- coding: utf-8 -*-
"""调试 RCTS004 编解码问题"""

from rcts_encoder import to_utf8_byte_string_x20, from_utf8_byte_string_x20


def test_encode_decode():
    """测试编解码"""
    original_sql = """SELECT "'h&lT(RR" as COLUMNNAME1,"'h&lT(RR" as DF01,"'h&lT&uV#uX" as COLUMNNAME2,"'h&lT&uV#uX" as DF02,"'h&lT(QV&w\" as COLUMNNAME3,"'h&lT(QV&w\" as DF03,"$i%^[&w\" as COLUMNNAME4,"$i%^[&w\" as DF04,"'y%" as COLUMNNAME5,"'y%" as DF05,"(Qy'Ry" as COLUMNNAME6,"(Qy'Ry" as DF06 FROM V_'h&lT%Qc&w1 where 1=1 AND "'h&lT&uV#uX" >=  '2026-04-05'    $#1$#100$#COLUMNNAME1$#COLUMNNAME1$#"""
    
    print("原始 SQL:")
    print(original_sql)
    print(f"\n长度：{len(original_sql)}")
    
    # 编码
    encoded = to_utf8_byte_string_x20(original_sql)
    print(f"\n编码后 (前 100 字符):")
    print(encoded[:100])
    
    # 解码
    decoded = from_utf8_byte_string_x20(encoded)
    print(f"\n解码后 (前 100 字符):")
    print(decoded[:100])
    
    # 比较
    print(f"\n比较结果:")
    print(f"  原始长度：{len(original_sql)}")
    print(f"  解码长度：{len(decoded)}")
    print(f"  是否相同：{original_sql == decoded}")
    
    if original_sql != decoded:
        print("\n差异分析:")
        for i in range(min(len(original_sql), len(decoded))):
            if original_sql[i] != decoded[i]:
                print(f"  位置 {i}: 原始='{original_sql[i]}'({ord(original_sql[i])}) vs 解码='{decoded[i]}'({ord(decoded[i])})")
                if i > 50:
                    print("  ... (只显示前 50 个差异)")
                    break


if __name__ == '__main__':
    test_encode_decode()
