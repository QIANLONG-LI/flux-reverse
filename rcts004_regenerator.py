# -*- coding: utf-8 -*-
"""
RCTS004 完整破解与重生成工具
功能：
1. 解码 RCTS004 获取原始 SQL
2. 修改日期参数
3. 重新编码生成新的 RCTS004
"""

from datetime import datetime, timedelta


def decode_rcts004(encoded_str):
    """解码 RCTS004 - 使用官方解码器"""
    from rcts_encoder import from_utf8_byte_string_x20
    return from_utf8_byte_string_x20(encoded_str)


def encode_rcts004(text):
    """编码为 RCTS004 - 使用官方编码器"""
    from rcts_encoder import to_utf8_byte_string_x20
    return to_utf8_byte_string_x20(text)


def modify_sql_date(sql_text, new_date=None):
    """修改 SQL 中的日期"""
    import re
    
    if new_date is None:
        new_date = datetime.now().strftime('%Y-%m-%d')
    
    # 匹配日期格式 'YYYY-MM-DD'
    date_pattern = r"'(\d{4}-\d{2}-\d{2})'"
    
    def replace_date(match):
        old_date = match.group(1)
        print(f"  找到日期：{old_date} → {new_date}")
        return f"'{new_date}'"
    
    modified_sql = re.sub(date_pattern, replace_date, sql_text)
    return modified_sql


def extract_sql_info(sql_text):
    """提取 SQL 信息"""
    import re
    
    info = {
        'columns': [],
        'table': '',
        'where': '',
        'date_filter': ''
    }
    
    # 提取表名
    table_match = re.search(r'FROM\s+(\w+)', sql_text, re.IGNORECASE)
    if table_match:
        info['table'] = table_match.group(1)
    
    # 提取 WHERE 条件
    where_match = re.search(r'where\s+(.+?)(?:$|ORDER)', sql_text, re.IGNORECASE | re.DOTALL)
    if where_match:
        info['where'] = where_match.group(1).strip()
        
        # 提取日期过滤
        date_match = re.search(r"\"\w+\".*?>=.*?'(\d{4}-\d{2}-\d{2})'", info['where'])
        if date_match:
            info['date_filter'] = date_match.group(1)
    
    # 提取列名
    column_pattern = r'"([^"]+)"\s+as\s+(COLUMNNAME\d+|DF\d+)'
    columns = re.findall(column_pattern, sql_text)
    
    seen = set()
    for col_name, alias in columns:
        if alias not in seen:
            info['columns'].append((col_name, alias))
            seen.add(alias)
    
    return info


def generate_new_rcts004(old_rcts004, target_date=None):
    """生成新的 RCTS004"""
    print("=" * 60)
    print("RCTS004 重生成工具")
    print("=" * 60)
    
    # 步骤 1: 解码
    print("\n[步骤 1] 解码原始 RCTS004...")
    decoded_sql = decode_rcts004(old_rcts004)
    print(f"✓ 解码成功，SQL 长度：{len(decoded_sql)} 字符")
    
    # 步骤 2: 显示原始信息
    print("\n[步骤 2] 原始 SQL 信息:")
    info = extract_sql_info(decoded_sql)
    print(f"  表名：{info['table']}")
    print(f"  日期过滤：{info['date_filter']}")
    print(f"  列数：{len(info['columns'])}")
    
    # 步骤 3: 修改日期
    print(f"\n[步骤 3] 修改日期为：{target_date or '今天'}")
    modified_sql = modify_sql_date(decoded_sql, target_date)
    
    # 步骤 4: 重新编码
    print("\n[步骤 4] 重新编码...")
    new_rcts004 = encode_rcts004(modified_sql)
    print(f"✓ 编码成功，长度：{len(new_rcts004.split(','))} 个数字")
    
    # 步骤 5: 验证
    print("\n[步骤 5] 验证新生成的 RCTS004...")
    verify_sql = decode_rcts004(new_rcts004)
    if verify_sql == modified_sql:
        print("✓ 验证通过！编解码一致")
    else:
        print("✗ 验证失败！编解码不一致")
        return None
    
    print("\n" + "=" * 60)
    print("✅ RCTS004 重生成完成！")
    print("=" * 60)
    
    return new_rcts004


# 测试用的真实 RCTS004
TEST_RCTS004 = "-57,-108,-94,-101,-94,-92,-109,-57,-59,39,104,127,38,108,84,40,82,82,-59,-57,-122,-140,-57,-92,-104,-101,-110,-102,-103,-103,-90,-102,-94,-74,-69,-59,39,104,127,38,108,84,40,82,82,-59,-57,-122,-140,-57,-93,-95,-73,-74,-69,-59,39,104,127,38,108,84,38,117,86,35,117,88,-59,-57,-122,-140,-57,-92,-104,-101,-110,-102,-103,-103,-90,-102,-94,-75,-69,-59,39,104,127,38,108,84,38,117,86,35,117,88,-59,-57,-122,-140,-57,-93,-95,-73,-75,-69,-59,39,104,127,38,108,84,40,81,86,38,119,92,-59,-57,-122,-140,-57,-92,-104,-101,-110,-102,-103,-103,-90,-102,-94,-76,-69,-59,39,104,127,38,108,84,40,81,86,38,119,92,-59,-57,-122,-140,-57,-93,-95,-73,-76,-69,-59,36,105,135,37,94,91,38,119,92,-59,-57,-122,-140,-57,-92,-104,-101,-110,-102,-103,-103,-90,-102,-94,-77,-69,-59,36,105,135,37,94,91,38,119,92,-59,-57,-122,-140,-57,-93,-95,-73,-77,-69,-59,39,121,139,37,131,128,-59,-57,-122,-140,-57,-92,-104,-101,-110,-102,-103,-103,-90,-102,-94,-78,-69,-59,39,121,139,37,131,128,-59,-57,-122,-140,-57,-93,-95,-73,-78,-69,-59,40,81,121,39,82,121,-59,-57,-122,-140,-57,-92,-104,-101,-110,-102,-103,-103,-90,-102,-94,-79,-69,-59,40,81,121,39,82,121,-59,-57,-122,-140,-57,-93,-95,-73,-79,-57,-95,-107,-104,-102,-57,-111,-120,39,104,127,38,108,84,37,81,99,38,119,132,-74,-57,-144,-129,-126,-139,-126,-57,-74,-86,-74,-57,-90,-103,-93,-57,-59,39,104,127,38,108,84,38,117,86,35,117,88,-59,-57,-87,-86,-57,-57,-64,-75,-73,-75,-79,-70,-73,-77,-70,-73,-76,-64,-57,-57,-57,-57,-61,-60,-74,-61,-60,-74,-73,-73,-61,-60,-92,-104,-101,-110,-102,-103,-103,-90,-102,-94,-74,-61,-60,-92,-104,-101,-110,-102,-103,-103,-90,-102,-94,-74,-61,-60,6799"


if __name__ == '__main__':
    # 测试
    print("\n" + "=" * 60)
    print("RCTS004 重生成测试")
    print("=" * 60)
    
    # 生成明天的日期（避免使用今天的日期导致服务器拒绝）
    tomorrow = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
    
    new_rcts004 = generate_new_rcts004(TEST_RCTS004, tomorrow)
    
    if new_rcts004:
        print(f"\n新的 RCTS004 (前 100 个字符):")
        print(f"  {new_rcts004[:100]}...")
        
        # 保存到文件
        with open('new_rcts004.txt', 'w', encoding='utf-8') as f:
            f.write(new_rcts004)
        print(f"\n✓ 已保存到 new_rcts004.txt")
        
        print("\n" + "=" * 60)
        print("✅ 测试完成！可以使用新的 RCTS004 进行查询了！")
        print("=" * 60)
