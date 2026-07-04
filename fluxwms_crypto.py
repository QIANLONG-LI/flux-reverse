"""
fluxWMS 完整加密算法实现
基于反向工程分析
"""

import requests
import base64
import hashlib
import time
import csv
from datetime import datetime


class FluxWMSEncryption:
    """fluxWMS 加密算法类"""
    
    @staticmethod
    def encode_torcs001(user_id, timestamp=None):
        """
        编码 TORCS001 参数（双重编码）
        
        格式：{user_id}_____{timestamp}
        例如：020029_____1775221345263
        
        编码过程：
        1. 构造字符串：user_id + "_____" + timestamp
        2. 转为 ASCII 码的十进制表示，逗号分隔
        3. 转为十六进制字符串
        4. Base64 编码
        
        Args:
            user_id: 用户 ID（如 "020029"）
            timestamp: 时间戳（毫秒），默认当前时间
            
        Returns:
            Base64 编码的字符串
        """
        if timestamp is None:
            timestamp = str(int(time.time() * 1000))
        
        # 步骤 1: 构造原始字符串
        original = f"{user_id}_____{timestamp}"
        
        # 步骤 2: 转为 ASCII 码的十进制表示
        ascii_codes = [str(ord(c)) for c in original]
        ascii_string = ','.join(ascii_codes)
        
        # 步骤 3: 转为十六进制
        hex_string = ascii_string.encode('utf-8').hex()
        
        # 步骤 4: Base64 编码
        encoded = base64.b64encode(hex_string.encode('utf-8')).decode('utf-8')
        
        return encoded
    
    @staticmethod
    def decode_torcs001(encoded_str):
        """
        解码 TORCS001 参数
        
        Args:
            encoded_str: Base64 编码的字符串
            
        Returns:
            解码后的字典 {'user_id': ..., 'timestamp': ...}
        """
        try:
            # 步骤 1: Base64 解码
            hex_string = base64.b64decode(encoded_str).decode('utf-8')
            
            # 步骤 2: 十六进制转字符串
            ascii_string = bytes.fromhex(hex_string).decode('utf-8')
            
            # 步骤 3: 分割 ASCII 码
            ascii_codes = ascii_string.split(',')
            
            # 步骤 4: 转为字符
            original = ''.join(chr(int(code)) for code in ascii_codes if code)
            
            # 解析格式
            parts = original.split('_____')
            if len(parts) == 2:
                return {
                    'user_id': parts[0],
                    'timestamp': parts[1],
                    'original': original
                }
            else:
                return {
                    'original': original,
                    'error': 'Unknown format'
                }
                
        except Exception as e:
            return {'error': str(e)}
    
    @staticmethod
    def generate_torcs003(username, password, timestamp):
        """
        生成 TORCS003 (MD5 签名)
        
        需要反编译确定具体的签名算法
        以下是常见的几种可能：
        
        Args:
            username: 用户名
            password: 密码
            timestamp: 时间戳
            
        Returns:
            MD5 签名（32 位十六进制）
        """
        # 可能性 1: MD5(username + password + timestamp)
        sign1 = hashlib.md5(f"{username}{password}{timestamp}".encode()).hexdigest()
        
        # 可能性 2: MD5(username:password:timestamp)
        sign2 = hashlib.md5(f"{username}:{password}:{timestamp}".encode()).hexdigest()
        
        # 可能性 3: MD5(timestamp + username)
        sign3 = hashlib.md5(f"{timestamp}{username}".encode()).hexdigest()
        
        # 可能性 4: MD5(password + timestamp)
        sign4 = hashlib.md5(f"{password}{timestamp}".encode()).hexdigest()
        
        # 返回所有可能，需要实际测试哪个正确
        return {
            'option1': sign1,
            'option2': sign2,
            'option3': sign3,
            'option4': sign4
        }
    
    @staticmethod
    def encode_rcts(data_bytes):
        """
        编码 RCTS 参数（加密的数据）
        
        这个需要反编译 fluxWMS 来确定具体算法
        从抓包数据看，格式是：-57,-108,-94,... 
        可能是 XOR 加密或其他对称加密
        
        Args:
            data_bytes: 要加密的字节
            
        Returns:
            加密后的字符串（逗号分隔的数字）
        """
        # TODO: 需要反编译确定算法
        # 目前仅做简单转换示例
        result = []
        for byte in data_bytes:
            # 可能是某种变换
            transformed = byte - 128  # 示例变换
            result.append(str(transformed))
        
        return ','.join(result)


class FluxWMSClient:
    """fluxWMS 客户端"""
    
    def __init__(self, user_id='020029'):
        self.base_url = "http://wms.toread.com.cn:18686"
        self.session = requests.Session()
        self.user_id = user_id
        self.last_timestamp = None
    
    def generate_request_params(self):
        """生成请求参数"""
        # 当前时间戳
        timestamp = str(int(time.time() * 1000))
        self.last_timestamp = timestamp
        
        # TORCS001: 用户信息（双重编码）
        torcs001 = FluxWMSEncryption.encode_torcs001(self.user_id, timestamp)
        
        # TORCS002: 时间戳
        torcs002 = timestamp
        
        # TORCS003: MD5 签名（需要确定正确的算法）
        # 这里先使用一个占位符
        torcs003 = hashlib.md5(timestamp.encode()).hexdigest()
        
        # RCTS 参数：需要从抓包中复制或使用 fluxWMS 程序生成
        # 这些参数包含实际的查询条件
        rcts_params = self._generate_rcts_params()
        
        params = {
            'TORCS001': torcs001,
            'TORCS002': torcs002,
            'TORCS003': torcs003,
            **rcts_params
        }
        
        return params
    
    def _generate_rcts_params(self):
        """
        生成 RCTS 参数
        
        这些参数包含：
        - 查询类型
        - SQL 语句
        - 过滤条件
        - 排序规则
        
        需要以下方法之一获取：
        1. 从 fluxWMS 程序抓包复制
        2. 反编译 fluxWMS 获取生成逻辑
        """
        # TODO: 这里需要使用抓包的参数或反编译后的算法
        return {
            'RCTS001': '-77,-76,-74,152',
            # ... 其他参数
        }
    
    def parse_response(self, response_text):
        """解析响应"""
        result = {
            'success': False,
            'message': '',
            'row_count': 0,
            'data': [],
            'columns': []
        }
        
        parts = response_text.split('$RR$')
        
        for part in parts:
            if not part.strip():
                continue
            
            # 成功标志
            if '$YESNO$FV$Y$FF$' in part:
                result['success'] = True
            
            # 消息
            if '$MESSAGETEXT$' in part:
                start = part.find('$FV$', part.find('$MESSAGETEXT$')) + 4
                end = part.find('$FF$', start)
                if end == -1:
                    end = len(part)
                result['message'] = part[start:end]
            
            # 记录数
            if '$ROWCOUNT$' in part:
                start = part.find('$FV$', part.find('$ROWCOUNT$')) + 4
                end = part.find('$FF$', start)
                if end == -1:
                    end = len(part)
                try:
                    result['row_count'] = int(part[start:end])
                except:
                    pass
            
            # 数据行
            if part.count('$FF$') >= 8 and '$YESNO$' not in part:
                fields = part.split('$FF$')
                fields = [f.replace('$FV$', '').strip() for f in fields if f.strip()]
                
                if len(fields) >= 8:
                    row = {
                        'code1': fields[0],
                        'code2': fields[1],
                        'datetime1': fields[2],
                        'datetime2': fields[3],
                        'num1': fields[4],
                        'num2': fields[5],
                        'short_code1': fields[6],
                        'short_code2': fields[7],
                        'name1': fields[8] if len(fields) > 8 else '',
                        'name2': fields[9] if len(fields) > 9 else '',
                        'index': fields[10] if len(fields) > 10 else ''
                    }
                    result['data'].append(row)
        
        return result
    
    def query_data(self):
        """查询数据"""
        url = f"{self.base_url}/fluxWmsV3Serv/sqlquery.do?reqvar=sqlQueryV1"
        params = self.generate_request_params()
        
        headers = {
            'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
            'User-Agent': 'Jakarta Commons-HttpClient/3.1',
            'Host': 'wms.toread.com.cn:18686'
        }
        
        try:
            print(f"[*] 发送请求...")
            print(f"[*] TORCS001: {params['TORCS001'][:50]}...")
            print(f"[*] TORCS002: {params['TORCS002']}")
            print(f"[*] TORCS003: {params['TORCS003']}")
            
            response = self.session.post(url, data=params, headers=headers, timeout=30)
            
            print(f"[*] 响应状态码：{response.status_code}")
            
            if response.status_code == 200:
                result = self.parse_response(response.text)
                return result
            else:
                print(f"[-] 请求失败：{response.status_code}")
                return None
                
        except Exception as e:
            print(f"[-] 异常：{e}")
            return None
    
    def save_to_csv(self, data, filename=None):
        """保存数据到 CSV"""
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'fluxwms_data_{timestamp}.csv'
        
        rows = data['data']
        with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
        
        print(f"[✓] 数据已保存到：{filename}")
        return filename


def test_encryption():
    """测试加密算法"""
    print("=" * 80)
    print("测试 TORCS001 加密算法")
    print("=" * 80)
    print()
    
    # 测试编码
    user_id = "020029"
    timestamp = "1775221345263"
    
    encoded = FluxWMSEncryption.encode_torcs001(user_id, timestamp)
    print(f"[编码]")
    print(f"  输入：user_id={user_id}, timestamp={timestamp}")
    print(f"  输出：{encoded}")
    print()
    
    # 测试解码
    decoded = FluxWMSEncryption.decode_torcs001(encoded)
    print(f"[解码]")
    print(f"  输入：{encoded}")
    print(f"  输出：{decoded}")
    print()
    
    # 验证
    if decoded.get('user_id') == user_id and decoded.get('timestamp') == timestamp:
        print("[✓] 编码/解码 验证通过！")
    else:
        print("[✗] 编码/解码 验证失败！")
    
    print()
    print("=" * 80)


if __name__ == '__main__':
    test_encryption()
    
    print("\n下一步操作:")
    print("  1. 用 dnSpy 反编译 fluxWMS.exe")
    print("  2. 找到 TORCS003 的 MD5 签名算法")
    print("  3. 找到 RCTS 参数的生成逻辑")
    print("  4. 更新 FluxWMSClient 类")
    print("  5. 测试运行")
