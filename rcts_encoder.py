# -*- coding: utf-8 -*-
"""
fluxWMS RCTS 参数加密工具
实现 Java ByteObjUtil.toUTF8ByteStringX20() 的 Python 版本
"""

import time
import base64
import hashlib


def to_utf8_byte_string_x20(str_value):
    """
    Python 实现 Java 的 ByteObjUtil.toUTF8ByteStringX20()
    
    编码规则:
    1. 将字符串转为 UTF-8 字节数组
    2. 对每个字节进行变换:
       - 如果字节 >= 0: 输出 -(byte + 25)
       - 如果字节 < 0: 输出 -(byte - 12)
    3. 最后附加所有字节的原始和作为校验
    
    Args:
        str_value: 要编码的字符串
        
    Returns:
        编码后的字符串，格式如："-77,-76,-74,152"
    """
    if not str_value or len(str_value) == 0:
        return ""
    
    # 转为 UTF-8 字节
    bytes_value = str_value.encode('utf-8')
    
    result = []
    total_sum = 0
    
    for byte in bytes_value:
        # Java byte 范围是 -128~127，Python 是 0~255
        # 需要转换
        if byte > 127:
            java_byte = byte - 256  # 转为负数
        else:
            java_byte = byte
        
        total_sum += java_byte
        
        # 应用变换公式
        if java_byte >= 0:
            encoded = -(java_byte + 25)
        else:
            encoded = -(java_byte - 12)
        
        result.append(str(encoded))
    
    # 添加校验和
    result.append(str(total_sum))
    
    return ','.join(result)


def from_utf8_byte_string_x20(encoded_str):
    """
    解码 toUTF8ByteStringX20 编码的字符串
    
    Args:
        encoded_str: 编码后的字符串，如 "-77,-76,-74,152"
        
    Returns:
        解码后的原始字符串
    """
    if not encoded_str or len(encoded_str) == 0:
        return ""
    
    parts = encoded_str.split(',')
    if len(parts) < 2:
        return ""
    
    # 最后一部分是校验和
    check_sum = int(parts[-1])
    encoded_values = parts[:-1]
    
    bytes_result = []
    calculated_sum = 0
    
    for value_str in encoded_values:
        encoded_value = int(value_str)
        
        # 逆变换
        # 原变换：if byte >= 0: encoded = -(byte + 25)
        #         else: encoded = -(byte - 12)
        # 逆变换：if encoded < 0: 
        #           byte = -encoded - 25 (当 byte >= 0)
        #           byte = -encoded + 12 (当 byte < 0)
        # 判断标准：如果 -encoded - 25 在 0-127 范围内，则是正数编码
        #          否则是负数编码
        
        temp_positive = -encoded_value - 25
        temp_negative = -encoded_value + 12
        
        if 0 <= temp_positive <= 127:
            java_byte = temp_positive
        elif -128 <= temp_negative < 0:
            java_byte = temp_negative
        else:
            #  fallback，使用原来的逻辑
            if encoded_value <= -25:
                java_byte = -encoded_value - 25
            else:
                java_byte = -encoded_value + 12
        
        calculated_sum += java_byte
        bytes_result.append(java_byte)
    
    # 验证校验和
    if calculated_sum != check_sum:
        print(f"警告：校验和不匹配！计算值：{calculated_sum}, 期望值：{check_sum}")
        return None
    
    # 转回字符串
    try:
        # Python 的 bytes() 要求值在 0-255 范围内
        # Java byte 是 -128~127，需要转换
        python_bytes = []
        for b in bytes_result:
            if b < 0:
                python_bytes.append(b + 256)  # 转为 0-255 范围
            else:
                python_bytes.append(b)
        
        bytes_array = bytes(python_bytes)
        return bytes_array.decode('utf-8')
    except Exception as e:
        print(f"解码失败：{e}")
        return None


class RCTSGenerator:
    """RCTS 参数生成器"""
    
    def __init__(self, rc_ver_no=431):
        self.rc_ver_no = rc_ver_no
        self.sequence = 0
    
    def generate_password_hash(self, password):
        """
        生成 RCTS003 所需的密码哈希（Base64 编码）
        
        Java 代码逻辑:
        1. 将密码转为 UTF-8 字节字符串表示（逗号分隔）
        2. 对字节字符串进行 Base64 编码
        
        Args:
            password: 原始密码
            
        Returns:
            Base64 编码后的字符串
        """
        if not password:
            return ""
        
        # 步骤 1: 转为 UTF-8 字节字符串表示（与 toUTF8ByteStringX20 类似但不加校验和）
        bytes_value = password.encode('utf-8')
        result = []
        
        for byte in bytes_value:
            java_byte = byte if byte <= 127 else byte - 256
            if java_byte >= 0:
                encoded = -(java_byte + 25)
            else:
                encoded = -(java_byte - 12)
            result.append(str(encoded))
        
        byte_string = ','.join(result)
        
        # 步骤 2: Base64 编码
        encoded = base64.b64encode(byte_string.encode('utf-8')).decode('utf-8')
        
        return encoded
    
    def generate_rcts_params(self, request_data=None, password=None):
        """
        生成所有 RCTS 参数
        
        Args:
            request_data: 请求数据字典
            password: 密码（用于生成 RCTS003，可选）
            
        Returns:
            包含所有 RCTS 参数的字典
        """
        if request_data is None:
            request_data = {}
        
        params = {}
        
        # RCTS001 - 版本号
        params['RCTS001'] = to_utf8_byte_string_x20(str(self.rc_ver_no))
        
        # RCTS002 - 时间戳 (毫秒)
        params['RCTS002'] = str(int(time.time() * 1000))
        
        # RCTS003 - 密码哈希（如果有密码）
        if password:
            params['RCTS003'] = to_utf8_byte_string_x20(self.generate_password_hash(password))
        
        # RCTS005 - 压缩标志（从抓包看是 'N'）
        params['RCTS005'] = to_utf8_byte_string_x20("N")
        
        # RCTS006 - 序列号
        self.sequence += 1
        params['RCTS006'] = to_utf8_byte_string_x20(str(self.sequence))
        
        # RCTS007 - IP 地址 (假设本地)
        params['RCTS007'] = to_utf8_byte_string_x20(request_data.get('client_ip', '127.0.0.1'))
        
        # RCTS008-RCTS015 - 根据请求数据设置
        params['RCTS008'] = to_utf8_byte_string_x20(request_data.get('servlet', ''))
        params['RCTS009'] = to_utf8_byte_string_x20(request_data.get('method', ''))
        params['RCTS010'] = to_utf8_byte_string_x20(request_data.get('function', ''))
        params['RCTS011'] = to_utf8_byte_string_x20(request_data.get('user_id', ''))
        params['RCTS012'] = to_utf8_byte_string_x20(request_data.get('language', 'en'))
        params['RCTS013'] = to_utf8_byte_string_x20(request_data.get('database', ''))
        params['RCTS014'] = to_utf8_byte_string_x20(request_data.get('class_name', ''))
        params['RCTS015'] = to_utf8_byte_string_x20(request_data.get('class_method', ''))
        
        # RCTS016 - 协议版本
        params['RCTS016'] = to_utf8_byte_string_x20("V2")
        
        # RCTS017 - 分页查询（从抓包看是 'Y'）
        params['RCTS017'] = to_utf8_byte_string_x20("Y")
        
        # RCTS018 - ASCII 编码（从抓包看默认是 'N'）
        params['RCTS018'] = to_utf8_byte_string_x20("N")
        
        # RCTS019 - UTF8 编码（从抓包看默认是 'Y'，但实际值是 -103,78 对应 "N"）
        params['RCTS019'] = to_utf8_byte_string_x20("N")
        
        # RCTS020 - 编码格式
        if request_data.get('encoding'):
            params['RCTS020'] = to_utf8_byte_string_x20(request_data['encoding'])
        
        # RCTS004 - SQL 数据 (如果有)
        if request_data.get('sql'):
            params['RCTS004'] = request_data['sql']
        
        return params


def test_encoder():
    """测试编码器"""
    print("=" * 60)
    print("RCTS 编码器测试")
    print("=" * 60)
    
    # 测试用例 1: 数字字符串
    test1 = "431"
    result1 = to_utf8_byte_string_x20(test1)
    print(f"\n测试 1: '{test1}'")
    print(f"编码结果：{result1}")
    print(f"预期：-77,-76,-74,152")
    
    # 解码测试
    decoded1 = from_utf8_byte_string_x20(result1)
    print(f"解码结果：{decoded1}")
    print(f"匹配：{decoded1 == test1}")
    
    # 测试用例 2: 字母
    test2 = "Y"
    result2 = to_utf8_byte_string_x20(test2)
    print(f"\n测试 2: '{test2}'")
    print(f"编码结果：{result2}")
    
    decoded2 = from_utf8_byte_string_x20(result2)
    print(f"解码结果：{decoded2}")
    print(f"匹配：{decoded2 == test2}")
    
    # 测试用例 3: 中文
    test3 = "测试"
    result3 = to_utf8_byte_string_x20(test3)
    print(f"\n测试 3: '{test3}'")
    print(f"编码结果：{result3}")
    
    decoded3 = from_utf8_byte_string_x20(result3)
    print(f"解码结果：{decoded3}")
    print(f"匹配：{decoded3 == test3}")
    
    # 测试用例 4: V2
    test4 = "V2"
    result4 = to_utf8_byte_string_x20(test4)
    print(f"\n测试 4: '{test4}'")
    print(f"编码结果：{result4}")
    
    # 测试用例 5: 空字符串
    test5 = ""
    result5 = to_utf8_byte_string_x20(test5)
    print(f"\n测试 5: 空字符串")
    print(f"编码结果：'{result5}' (应该是空字符串)")
    
    print("\n" + "=" * 60)


def test_rcts_generator():
    """测试 RCTS 参数生成器"""
    print("\n" + "=" * 60)
    print("RCTS 参数生成器测试")
    print("=" * 60)
    
    generator = RCTSGenerator(rc_ver_no=431)
    
    request_data = {
        'servlet': 'CommonRequestServlet',
        'method': 'executeQuery',
        'function': '库存查询',
        'user_id': 'admin',
        'language': 'zh_CN',
        'database': 'wms_db',
        'class_name': 'com.flux.wms.biz.InventoryBiz',
        'class_method': 'queryStock',
        'is_page_query': True,
        'is_to_ascii': False,
        'is_to_utf8': True,
        'encoding': 'UTF-8',
        'client_ip': '192.168.1.100'
    }
    
    params = generator.generate_rcts_params(request_data)
    
    print("\n生成的 RCTS 参数:")
    for key, value in sorted(params.items()):
        print(f"  {key}: {value}")
    
    print("\n" + "=" * 60)


if __name__ == '__main__':
    # 运行测试
    test_encoder()
    test_rcts_generator()
    
    print("\n✅ 所有测试完成！")
    print("\n下一步:")
    print("1. 验证编码结果是否与 Java 版本一致")
    print("2. 集成到 fluxwms_spider_v3.py")
    print("3. 破解 RCTS003 (MD5 签名)")
