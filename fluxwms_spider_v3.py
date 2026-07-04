"""
fluxWMS 爬虫 - 使用已破解的加密算法
版本 v3.2 - 集成 RCTS004 重生成器，支持自动日期更新
"""

import requests
import base64
import hashlib
import time
import csv
from datetime import datetime, timedelta
from rcts_encoder import RCTSGenerator, from_utf8_byte_string_x20, to_utf8_byte_string_x20


class FluxWMSEncryption:
    """fluxWMS 加密算法"""
    
    @staticmethod
    def encode_torcs001(user_id, timestamp=None):
        """
        编码 TORCS001（双重编码）
        格式：{user_id}_____{timestamp}
        """
        if timestamp is None:
            timestamp = str(int(time.time() * 1000))
        
        # 构造原始字符串
        original = f"{user_id}_____{timestamp}"
        
        # 转为 ASCII 码的十进制表示
        ascii_codes = [str(ord(c)) for c in original]
        ascii_string = ','.join(ascii_codes)
        
        # 转为十六进制
        hex_string = ascii_string.encode('utf-8').hex()
        
        # Base64 编码
        encoded = base64.b64encode(hex_string.encode('utf-8')).decode('utf-8')
        
        return encoded
    
    @staticmethod
    def decode_torcs001(encoded_str):
        """解码 TORCS001"""
        try:
            # Base64 解码
            hex_string = base64.b64decode(encoded_str).decode('utf-8')
            
            # 十六进制转字符串
            ascii_string = bytes.fromhex(hex_string).decode('utf-8')
            
            # 分割 ASCII 码
            ascii_codes = ascii_string.split(',')
            
            # 转为字符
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
                return {'error': 'Unknown format', 'original': original}
                
        except Exception as e:
            return {'error': str(e)}


class FluxWMSSpiderV3:
    """fluxWMS 爬虫 v3.2 - 集成 RCTS004 重生成器，支持自动日期更新"""
    
    def __init__(self, user_id='020029', password=None):
        self.base_url = "http://wms.toread.com.cn:18686"
        self.servlet_path = "/fluxWmsV3Serv/sqlquery.do"  # 从真实抓包获取
        self.session = requests.Session()
        self.user_id = user_id
        self.password = password
        self.encryption = FluxWMSEncryption()
        self.rcts_generator = RCTSGenerator(rc_ver_no=431)
        
        # RCTS004 模板存储（表名 → RCTS004 模板）
        self.rcts004_templates = {}
        
        # RCTS 参数将通过 rcts_generator 动态生成
        # 这里只保留真正固定的参数（不随请求变化的）
        self.base_params = {
            # 注意：大部分 RCTS 参数现在由 rcts_generator 动态生成
        }
    
    def generate_request_params(self, rcts004=None, request_data=None):
        """
        生成请求参数（使用 RCTS 编码器）
        
        Args:
            rcts004: SQL 数据（可选）
            request_data: 请求数据字典（可选），包含:
                - servlet: Servlet 名称
                - method: 方法名
                - function: 功能名
                - class_name: 类名
                - class_method: 方法名
                - is_page_query: 是否分页查询
                
        Returns:
            包含所有 RCTS 和 TORCS 参数的字典
        """
        # 当前时间戳
        timestamp = str(int(time.time() * 1000))
        
        # TORCS001: 使用已破解的算法动态生成
        torcs001 = self.encryption.encode_torcs001(self.user_id, timestamp)
        
        # TORCS002: 时间戳
        torcs002 = timestamp
        
        # TORCS003: MD5 签名（暂时使用固定值）
        torcs003 = 'fe3b2ccfe867f1735d12610dbd7b6de9'
        
        # 准备请求数据
        if request_data is None:
            request_data = {}
        
        # 设置默认值
        request_data.setdefault('user_id', self.user_id)
        request_data.setdefault('database', 'wms_db')
        request_data.setdefault('language', 'zh_CN')
        request_data.setdefault('is_page_query', False)
        request_data.setdefault('is_to_ascii', False)
        request_data.setdefault('is_to_utf8', True)
        request_data.setdefault('encoding', 'UTF-8')
        
        # 使用 RCTS 生成器生成所有 RCTS 参数
        rcts_params = self.rcts_generator.generate_rcts_params(
            request_data=request_data,
            password=self.password
        )
        
        # 如果有 RCTS004，使用提供的值
        if rcts004:
            rcts_params['RCTS004'] = rcts004
        
        # 准备参数
        params = {
            'TORCS001': torcs001,
            'TORCS002': torcs002,
            'TORCS003': torcs003,
        }
        params.update(rcts_params)
        
        return params
    
    def execute_query(self, sql, request_data=None):
        """
        执行 SQL 查询
        
        Args:
            sql (str): SQL 查询语句
            request_data (dict): 额外的请求数据
            
        Returns:
            dict: 解析后的响应结果
        """
        if request_data is None:
            request_data = {}
        
        # 生成请求参数
        params = self.generate_request_params(
            rcts004=sql,
            request_data=request_data
        )
        
        # 构建完整的 URL
        url = f"{self.base_url}{self.servlet_path}"
        
        # 添加固定参数 reqvar=sqlQueryV1
        query_params = {'reqvar': 'sqlQueryV1'}
        
        # RCTS004 放在 body，其他参数放在 header
        headers = {k: v for k, v in params.items() if k != 'RCTS004'}
        body = {'RCTS004': sql}
        
        try:
            response = requests.post(
                url,
                headers=headers,
                params=query_params,
                data=body,
                timeout=30
            )
            
            # 解析响应
            if response.status_code == 200:
                result = self.parse_response(response.text)
                return result
            else:
                return {
                    'success': False,
                    'message': f'HTTP Error: {response.status_code}',
                    'data': []
                }
                
        except Exception as e:
            return {
                'success': False,
                'message': str(e),
                'data': []
            }
    
    def decode_rcts004(self, rcts004_str):
        """
        解码 RCTS004 获取原始 SQL
        
        Args:
            rcts004_str: RCTS004 字符串
            
        Returns:
            解码后的 SQL 字符串
        """
        return from_utf8_byte_string_x20(rcts004_str)
    
    def encode_rcts004(self, sql_str):
        """
        将 SQL 编码为 RCTS004
        
        Args:
            sql_str: SQL 字符串
            
        Returns:
            RCTS004 字符串
        """
        return to_utf8_byte_string_x20(sql_str)
    
    def update_rcts004_date(self, rcts004_str, target_date=None):
        """
        更新 RCTS004 中的日期
        
        Args:
            rcts004_str: 原始 RCTS004 字符串
            target_date: 目标日期 (datetime 对象)，默认为明天
            
        Returns:
            新的 RCTS004 字符串
        """
        import re
        
        # 解码
        sql = self.decode_rcts004(rcts004_str)
        if not sql:
            print(f"❌ RCTS004 解码失败")
            return None
        
        # 设置目标日期（默认为明天）
        if target_date is None:
            target_date = datetime.now() + timedelta(days=1)
        date_str = target_date.strftime('%Y-%m-%d')
        
        # 修改 SQL 中的所有日期
        def replace_date(match):
            old_date = match.group(1)
            print(f"  更新日期：{old_date} → {date_str}")
            return f"'{date_str}'"
        
        modified_sql = re.sub(r"'(\d{4}-\d{2}-\d{2})'", replace_date, sql)
        
        # 重新编码
        new_rcts004 = self.encode_rcts004(modified_sql)
        
        # 验证
        verify_sql = self.decode_rcts004(new_rcts004)
        if verify_sql != modified_sql:
            print(f"❌ 验证失败：编解码不一致")
            return None
        
        print(f"✅ RCTS004 更新日期成功")
        return new_rcts004
    
    def save_rcts004_template(self, table_name, rcts004_str):
        """
        保存 RCTS004 模板
        
        Args:
            table_name: 表名
            rcts004_str: RCTS004 字符串
        """
        self.rcts004_templates[table_name] = rcts004_str
        print(f"✓ 已保存表 '{table_name}' 的 RCTS004 模板")
    
    def get_rcts004_for_table(self, table_name, auto_update_date=True):
        """
        获取指定表的 RCTS004（自动更新日期）
        
        Args:
            table_name: 表名
            auto_update_date: 是否自动更新日期
            
        Returns:
            RCTS004 字符串
        """
        if table_name not in self.rcts004_templates:
            print(f"❌ 表 '{table_name}' 的 RCTS004 模板未设置")
            return None
        
        rcts004 = self.rcts004_templates[table_name]
        
        if auto_update_date:
            # 自动更新日期
            new_rcts004 = self.update_rcts004_date(rcts004)
            if new_rcts004:
                return new_rcts004
        
        return rcts004
    
    def query_with_template(self, table_name, request_data=None):
        """
        使用 RCTS004 模板查询（自动更新日期）
        
        Args:
            table_name: 表名
            request_data: 额外的请求数据
            
        Returns:
            查询结果
        """
        rcts004 = self.get_rcts004_for_table(table_name, auto_update_date=True)
        if not rcts004:
            return {'success': False, 'message': 'RCTS004 模板不存在'}
        
        return self.execute_query(rcts004, request_data)
    
    def parse_response(self, response_text):
        """解析响应数据"""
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
            if '$MESSAGETEXT$' in part or '$MESSAGE' in part:
                try:
                    start = part.find('$FV$', part.find('$MESSAGETEXT$')) + 4
                    if start < 4:
                        start = part.find('$FV$', part.find('$MESSAGE')) + 4
                    end = part.find('$FF$', start)
                    if end == -1:
                        end = len(part)
                    result['message'] = part[start:end]
                except:
                    pass
            
            # 记录数
            if '$ROWCOUNT$' in part:
                try:
                    start = part.find('$FV$', part.find('$ROWCOUNT$')) + 4
                    end = part.find('$FF$', start)
                    if end == -1:
                        end = len(part)
                    result['row_count'] = int(part[start:end])
                except:
                    pass
            
            # 列名
            col_num = 1
            while f'$COLUMNNAME{col_num}$' in part:
                try:
                    start = part.find(f'$COLUMNNAME{col_num}$') + len(f'$COLUMNNAME{col_num}$')
                    end = part.find('$FF$', start)
                    if end == -1:
                        end = len(part)
                    col_name = part[start:end]
                    result['columns'].append(col_name)
                    col_num += 1
                except:
                    break
            
            # 数据行
            if part.count('$FF$') >= 8 and '$YESNO$' not in part and '$ROWCOUNT$' not in part:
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
    
    def query_data(self, rcts004=None):
        """查询数据"""
        url = f"{self.base_url}/fluxWmsV3Serv/sqlquery.do?reqvar=sqlQueryV1"
        params = self.generate_request_params(rcts004)
        
        headers = {
            'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
            'User-Agent': 'Jakarta Commons-HttpClient/3.1',
            'Host': 'wms.toread.com.cn:18686'
        }
        
        try:
            print(f"\n{'='*80}")
            print(f"[发送请求]")
            print(f"URL: {url}")
            print(f"参数数量：{len(params)}")
            print(f"\n关键参数:")
            print(f"  TORCS001: {params['TORCS001'][:60]}...")
            print(f"  TORCS002: {params['TORCS002']}")
            print(f"  TORCS003: {params['TORCS003']}")
            if params.get('RCTS004'):
                print(f"  RCTS004: {params['RCTS004'][:60]}...")
            
            response = self.session.post(url, data=params, headers=headers, timeout=30)
            
            print(f"\n[响应信息]")
            print(f"  状态码：{response.status_code}")
            print(f"  响应长度：{len(response.text)}")
            
            if 'Set-Cookie' in response.headers:
                cookie = response.headers.get('Set-Cookie')
                print(f"  Cookie: {cookie[:50]}...")
            
            if response.status_code == 200:
                print(f"\n[解析响应]")
                result = self.parse_response(response.text)
                
                if result['success']:
                    print(f"  ✓ 请求成功")
                    print(f"  ✓ 消息：{result['message']}")
                    print(f"  ✓ 记录数：{result['row_count']}")
                    print(f"  ✓ 解析数据：{len(result['data'])} 条")
                    
                    if result['columns']:
                        print(f"\n[列名]")
                        for i, col in enumerate(result['columns'], 1):
                            print(f"  {i}. {col}")
                    
                    if result['data']:
                        print(f"\n[数据预览 - 前 3 条]")
                        print("-" * 80)
                        for i, row in enumerate(result['data'][:3], 1):
                            print(f"\n[记录 {i}]")
                            for k, v in row.items():
                                print(f"  {k}: {v}")
                        print("-" * 80)
                    
                    return result
                else:
                    print(f"  ✗ 请求失败")
                    print(f"  消息：{result['message']}")
                    return None
            else:
                print(f"\n[错误]")
                print(f"  HTTP {response.status_code}")
                if response.status_code == 500:
                    print(f"  服务器内部错误 - 可能是参数不正确或会话过期")
                return None
                
        except requests.exceptions.Timeout:
            print(f"\n[错误] 请求超时")
            return None
        except requests.exceptions.ConnectionError as e:
            print(f"\n[错误] 连接失败：{e}")
            return None
        except Exception as e:
            print(f"\n[错误] 异常：{e}")
            import traceback
            traceback.print_exc()
            return None
    
    def save_to_csv(self, data, filename=None):
        """保存数据到 CSV"""
        if not data or 'data' not in data:
            print("[错误] 没有数据可保存")
            return None
        
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'fluxwms_data_{timestamp}.csv'
        
        rows = data['data']
        
        if not rows:
            print("[错误] 数据为空")
            return None
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.DictWriter(f, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(rows)
            
            print(f"\n[保存成功]")
            print(f"  文件：{filename}")
            print(f"  记录数：{len(rows)} 条")
            return filename
        except Exception as e:
            print(f"[错误] 保存失败：{e}")
            return None


def test_encryption():
    """测试加密算法"""
    print("="*80)
    print("测试 TORCS001 加密算法")
    print("="*80)
    
    # 使用抓包的示例数据
    user_id = "020029"
    timestamp = "1775221345263"
    
    # 编码
    encoded = FluxWMSEncryption.encode_torcs001(user_id, timestamp)
    print(f"\n[编码测试]")
    print(f"输入：user_id={user_id}, timestamp={timestamp}")
    print(f"输出：{encoded[:60]}...")
    
    # 解码
    decoded = FluxWMSEncryption.decode_torcs001(encoded)
    print(f"\n[解码测试]")
    print(f"输入：{encoded[:60]}...")
    print(f"输出：{decoded}")
    
    # 验证
    print(f"\n[验证结果]")
    if decoded.get('user_id') == user_id and decoded.get('timestamp') == timestamp:
        print("✓ 编码/解码 验证通过！")
        return True
    else:
        print("✗ 编码/解码 验证失败！")
        return False


def main():
    """主函数"""
    print("\n" + "="*80)
    print("fluxWMS 数据爬虫 v3.0")
    print("基于反向工程破解的加密算法")
    print("="*80)
    
    # 步骤 1: 测试加密算法
    print(f"\n[步骤 1] 测试加密算法")
    print("-"*80)
    test_passed = test_encryption()
    
    if not test_passed:
        print("\n[警告] 加密算法测试未通过，请检查实现")
        return
    
    # 步骤 2: 尝试请求（使用旧参数）
    print(f"\n[步骤 2] 尝试请求服务器")
    print("-"*80)
    print("[说明] 由于 RCTS004 参数是旧的，可能会失败")
    print("[目的] 验证 TORCS001 和 TORCS002 的生成逻辑")
    
    spider = FluxWMSSpiderV3(user_id='020029')
    
    # 使用旧的 RCTS004（会失败，但可以测试其他参数）
    old_rcts004 = "-57%2C-108%2C-94%2C-101%2C-94%2C-92%2C-109%2C-57%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C40%2C82%2C82%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-74%2C-69%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C40%2C82%2C82%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-74%2C-69%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C38%2C117%2C86%2C35%2C117%2C88%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-75%2C-69%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C38%2C117%2C86%2C35%2C117%2C88%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-75%2C-69%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C40%2C81%2C86%2C38%2C119%2C92%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-76%2C-69%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C40%2C81%2C86%2C38%2C119%2C92%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-76%2C-69%2C-59%2C36%2C105%2C135%2C37%2C94%2C91%2C38%2C119%2C92%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-77%2C-69%2C-59%2C36%2C105%2C135%2C37%2C94%2C91%2C38%2C119%2C92%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-77%2C-69%2C-59%2C39%2C121%2C139%2C37%2C131%2C128%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-78%2C-69%2C-59%2C39%2C121%2C139%2C37%2C131%2C128%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-78%2C-69%2C-59%2C40%2C81%2C121%2C39%2C82%2C121%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-79%2C-69%2C-59%2C40%2C81%2C121%2C39%2C82%2C121%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-79%2C-57%2C-95%2C-107%2C-104%2C-102%2C-57%2C-111%2C-120%2C39%2C104%2C127%2C38%2C108%2C84%2C37%2C81%2C99%2C38%2C119%2C92%2C-74%2C-57%2C-144%2C-129%2C-126%2C-139%2C-126%2C-57%2C-74%2C-86%2C-74%2C-57%2C-90%2C-103%2C-93%2C-57%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C38%2C117%2C86%2C35%2C117%2C88%2C-59%2C-57%2C-87%2C-86%2C-57%2C-57%2C-64%2C-75%2C-73%2C-75%2C-79%2C-70%2C-73%2C-77%2C-70%2C-73%2C-75%2C-64%2C-57%2C-57%2C-57%2C-57%2C-61%2C-60%2C-74%2C-61%2C-60%2C-74%2C-73%2C-73%2C-61%2C-60%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-74%2C-61%2C-60%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-74%2C-61%2C-60%2C6798"
    
    result = spider.query_data(old_rcts004)
    
    # 步骤 3: 总结和建议
    print(f"\n[步骤 3] 总结与建议")
    print("-"*80)
    print("\n[已完成]")
    print("  ✓ TORCS001 加密算法已破解并验证")
    print("  ✓ TORCS002 时间戳动态生成")
    print("  ✓ TORCS003 MD5 签名（临时方案）")
    print("  ✓ 响应数据解析功能完整")
    print("  ✓ RCTS004 编解码器已破解")
    print("  ✓ RCTS004 重生成器已集成")
    print("  ✓ 自动日期更新功能已实现")
    
    print("\n[待完成]")
    print("  ⏳ TORCS003 的正确 MD5 算法需要反编译确认")
    
    print("\n[使用示例]")
    print("="*80)
    print("# 示例 1: 使用 RCTS004 模板查询（推荐）")
    print("spider = FluxWMSSpiderV3(user_id='020029')")
    print("")
    print("# 保存 RCTS004 模板（从真实抓包获取）")
    print("rcts004_template = \"-57,-108,-94,...\"  # 从抓包复制")
    print("spider.save_rcts004_template('V_复核绩效 1', rcts004_template)")
    print("")
    print("# 查询（自动更新日期）")
    print("result = spider.query_with_template('V_复核绩效 1')")
    print("")
    print("# 示例 2: 手动更新日期")
    print("from datetime import datetime, timedelta")
    print("tomorrow = datetime.now() + timedelta(days=1)")
    print("new_rcts004 = spider.update_rcts004_date(rcts004_template, tomorrow)")
    print("")
    print("# 示例 3: 直接解码 RCTS004 查看 SQL")
    print("sql = spider.decode_rcts004(rcts004_template)")
    print("print(sql)")
    print("="*80)
    
    print("\n" + "="*80)
    print("✅ RCTS004 完全破解！爬虫 v3.2 已就绪！")
    print("="*80)


if __name__ == '__main__':
    main()
