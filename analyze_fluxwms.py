"""
fluxWMS 程序分析工具
帮助分析程序的加密算法和网络请求逻辑
"""

import os
import sys
import base64
import hashlib
import json
from datetime import datetime

class FluxWMSAnalyzer:
    """fluxWMS 程序分析器"""
    
    def __init__(self):
        self.base_url = "http://wms.toread.com.cn:18686"
        self.analysis_results = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'program_info': {},
            'encryption_methods': [],
            'network_endpoints': [],
            'parameters': {}
        }
    
    def analyze_torcs001(self, encoded_value):
        """
        分析 TORCS001 参数（Base64 编码）
        
        Args:
            encoded_value: Base64 编码的字符串
        """
        print("=" * 80)
        print("分析 TORCS001 (Base64 编码)")
        print("=" * 80)
        
        try:
            # Base64 解码
            decoded = base64.b64decode(encoded_value).decode('utf-8')
            print(f"[✓] Base64 解码成功:")
            print(f"    编码：{encoded_value[:50]}...")
            print(f"    解码：{decoded}")
            print()
            
            # 尝试解析为十六进制
            if all(c in '0123456789abcdefABCDEF,' for c in decoded):
                print(f"[✓] 可能是十六进制数据")
                
                # 转换为字节
                hex_values = decoded.split(',')
                bytes_data = bytes([int(h, 16) for h in hex_values if h])
                
                # 尝试解码为字符串
                try:
                    text = bytes_data.decode('utf-8')
                    print(f"    UTF-8 解码：{text}")
                except:
                    print(f"    UTF-8 解码失败")
                
                # 尝试解码为 ASCII
                try:
                    text = bytes_data.decode('ascii')
                    print(f"    ASCII 解码：{text}")
                except:
                    pass
                    
            # 尝试直接作为字符串
            else:
                print(f"[✓] 可能是普通字符串")
                print(f"    长度：{len(decoded)}")
                print(f"    内容：{decoded}")
            
            self.analysis_results['parameters']['TORCS001'] = {
                'encoded': encoded_value,
                'decoded': decoded,
                'type': 'base64'
            }
            
            return decoded
            
        except Exception as e:
            print(f"[✗] 解码失败：{e}")
            return None
    
    def analyze_torcs002(self, timestamp_str):
        """
        分析 TORCS002 参数（时间戳）
        
        Args:
            timestamp_str: 时间戳字符串
        """
        print("=" * 80)
        print("分析 TORCS002 (时间戳)")
        print("=" * 80)
        
        try:
            timestamp = int(timestamp_str)
            
            # 判断是秒还是毫秒
            if timestamp > 10000000000:
                # 毫秒
                dt = datetime.fromtimestamp(timestamp / 1000)
                print(f"[✓] 毫秒时间戳: {timestamp}")
                print(f"    对应时间：{dt.strftime('%Y-%m-%d %H:%M:%S')}")
            else:
                # 秒
                dt = datetime.fromtimestamp(timestamp)
                print(f"[✓] 秒时间戳：{timestamp}")
                print(f"    对应时间：{dt.strftime('%Y-%m-%d %H:%M:%S')}")
            
            self.analysis_results['parameters']['TORCS002'] = {
                'value': timestamp_str,
                'datetime': dt.strftime('%Y-%m-%d %H:%M:%S'),
                'type': 'timestamp'
            }
            
            return timestamp
            
        except Exception as e:
            print(f"[✗] 解析失败：{e}")
            return None
    
    def analyze_torcs003(self, md5_str):
        """
        分析 TORCS003 参数（MD5 签名）
        
        Args:
            md5_str: MD5 字符串
        """
        print("=" * 80)
        print("分析 TORCS003 (MD5 签名)")
        print("=" * 80)
        
        # MD5 特征
        if len(md5_str) == 32 and all(c in '0123456789abcdefABCDEF' for c in md5_str):
            print(f"[✓] 符合 MD5 格式")
            print(f"    值：{md5_str}")
            print(f"    长度：32")
            print(f"    字符集：十六进制")
            
            self.analysis_results['parameters']['TORCS003'] = {
                'value': md5_str,
                'type': 'md5',
                'length': 32
            }
            
            # 尝试暴力破解常见的签名组合
            print("\n[尝试分析签名来源]")
            test_strings = [
                "test",
                "admin",
                "user",
                "fluxwms",
                "toread",
            ]
            
            for test_str in test_strings:
                test_md5 = hashlib.md5(test_str.encode()).hexdigest()
                if test_md5 == md5_str:
                    print(f"[✓] 找到匹配的原始字符串：{test_str}")
                    return test_str
            
            print(f"[!] 未在常见字符串中找到匹配")
            
            return md5_str
        else:
            print(f"[✗] 不符合 MD5 格式")
            print(f"    值：{md5_str}")
            print(f"    长度：{len(md5_str)}")
            return None
    
    def analyze_rcts(self, rcts_data):
        """
        分析 RCTS 参数（加密数据）
        
        Args:
            rcts_data: RCTS 参数字典
        """
        print("=" * 80)
        print("分析 RCTS 参数 (加密数据)")
        print("=" * 80)
        
        for key, value in rcts_data.items():
            if not value:
                print(f"\n[{key}] 空值")
                continue
            
            print(f"\n[{key}]")
            print(f"    长度：{len(value)}")
            print(f"    前 50 字符：{value[:50]}...")
            
            # 分析格式
            if ',' in value:
                parts = value.split(',')
                print(f"    分段数：{len(parts)}")
                
                # 检查是否都是数字
                try:
                    numbers = [int(p) for p in parts if p]
                    print(f"    数值范围：{min(numbers)} ~ {max(numbers)}")
                    print(f"    平均值：{sum(numbers) / len(numbers):.2f}")
                    
                    # 可能是字节数组
                    if all(-128 <= n <= 255 for n in numbers):
                        print(f"    [可能是字节数组]")
                        
                        # 尝试转换为字节
                        bytes_data = bytes([n & 0xFF for n in numbers if -128 <= n <= 255])
                        
                        # 尝试解码
                        try:
                            text = bytes_data.decode('utf-8')
                            print(f"    UTF-8 解码：{text[:100]}...")
                        except:
                            pass
                
                except:
                    pass
            
            # 检查是否有 URL 编码
            if '%' in value:
                print(f"    [包含 URL 编码]")
                from urllib.parse import unquote
                decoded = unquote(value)
                print(f"    URL 解码：{decoded[:50]}...")
        
        self.analysis_results['parameters']['RCTS'] = rcts_data
    
    def analyze_response(self, response_text):
        """
        分析响应数据
        
        Args:
            response_text: 响应文本
        """
        print("=" * 80)
        print("分析响应数据")
        print("=" * 80)
        
        # 分割记录
        records = response_text.split('$RR$')
        
        print(f"[✓] 记录数：{len(records)}")
        
        # 分析第一条记录（元数据）
        if records:
            first_record = records[0]
            
            # 查找列名
            column_names = []
            col_num = 1
            while f'$COLUMNNAME{col_num}$' in first_record:
                start = first_record.find(f'$COLUMNNAME{col_num}$') + len(f'$COLUMNNAME{col_num}$')
                end = first_record.find('$FF$', start)
                if end == -1:
                    end = len(first_record)
                col_name = first_record[start:end]
                column_names.append(col_name)
                col_num += 1
            
            if column_names:
                print(f"\n[列名定义]:")
                for i, name in enumerate(column_names, 1):
                    print(f"  {i}. {name}")
            
            # 查找成功标志
            if '$YESNO$FV$Y$FF$' in first_record:
                print(f"\n[✓] 请求成功")
            else:
                print(f"\n[✗] 请求失败")
            
            # 查找消息
            if '$MESSAGETEXT$' in first_record:
                start = first_record.find('$MESSAGETEXT$') + len('$MESSAGETEXT$')
                end = first_record.find('$FF$', start)
                if end == -1:
                    end = len(first_record)
                message = first_record[start:end].replace('$FV$', '')
                print(f"\n[消息]: {message}")
            
            # 查找记录数
            if '$ROWCOUNT$' in first_record:
                start = first_record.find('$ROWCOUNT$') + len('$ROWCOUNT$')
                end = first_record.find('$FF$', start)
                if end == -1:
                    end = len(first_record)
                try:
                    count = int(first_record[start:end].replace('$FV$', ''))
                    print(f"\n[记录数]: {count}")
                except:
                    pass
        
        # 分析数据记录
        data_records = [r for r in records[1:] if r.strip()]
        if data_records:
            print(f"\n[数据记录]: {len(data_records)} 条")
            
            # 分析第一条数据
            first_data = data_records[0]
            fields = first_data.split('$FF$')
            fields = [f.replace('$FV$', '').strip() for f in fields if f.strip()]
            
            print(f"\n[第一条数据结构]:")
            print(f"  字段数：{len(fields)}")
            for i, field in enumerate(fields[:10], 1):  # 显示前 10 个字段
                print(f"  {i}. {field}")
        
        self.analysis_results['response'] = {
            'record_count': len(records),
            'data_count': len(data_records),
            'columns': column_names if 'column_names' in locals() else []
        }
    
    def save_analysis(self, filename='analysis_result.json'):
        """保存分析结果"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.analysis_results, f, ensure_ascii=False, indent=2)
            
            print(f"\n[✓] 分析结果已保存到：{filename}")
            return filename
        except Exception as e:
            print(f"[✗] 保存失败：{e}")
            return None
    
    def generate_python_code(self):
        """生成 Python 实现代码"""
        print("\n" + "=" * 80)
        print("生成 Python 实现代码")
        print("=" * 80)
        
        code = """
# 根据分析生成的 Python 代码示例

import requests
import base64
import hashlib
import time

class FluxWMSClient:
    def __init__(self):
        self.base_url = "http://wms.toread.com.cn:18686"
        self.session = requests.Session()
    
    def generate_signature(self, *args):
        \"\"\"生成 MD5 签名\"\"\"
        sign_str = "".join(str(arg) for arg in args)
        return hashlib.md5(sign_str.encode('utf-8')).hexdigest()
    
    def encode_user_info(self, username, password):
        \"\"\"编码用户信息\"\"\"
        timestamp = str(int(time.time() * 1000))
        user_info = f"{username}:{password}:{timestamp}"
        return base64.b64encode(user_info.encode('utf-8')).decode('utf-8')
    
    def query_data(self, username, password):
        \"\"\"查询数据\"\"\"
        url = f"{self.base_url}/fluxWmsV3Serv/sqlquery.do?reqvar=sqlQueryV1"
        
        # 生成参数
        torcs001 = self.encode_user_info(username, password)
        torcs002 = str(int(time.time() * 1000))
        torcs003 = self.generate_signature(username, password, torcs002)
        
        # TODO: 这里需要根据实际分析的加密算法生成 RCTS 参数
        rcts_params = self.generate_rcts_params()
        
        params = {
            'TORCS001': torcs001,
            'TORCS002': torcs002,
            'TORCS003': torcs003,
            **rcts_params
        }
        
        headers = {
            'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
            'User-Agent': 'Jakarta Commons-HttpClient/3.1',
            'Host': 'wms.toread.com.cn:18686'
        }
        
        response = self.session.post(url, data=params, headers=headers)
        return self.parse_response(response.text)
    
    def generate_rcts_params(self):
        \"\"\"生成 RCTS 参数（需要反编译后实现）\"\"\"
        # TODO: 实现加密算法
        return {}
    
    def parse_response(self, response_text):
        \"\"\"解析响应\"\"\"
        # 实现解析逻辑
        pass

# 使用示例
if __name__ == '__main__':
    client = FluxWMSClient()
    # result = client.query_data('username', 'password')
"""
        
        print(code)
        return code


def main():
    """主函数"""
    print("=" * 80)
    print("fluxWMS 程序分析工具 v1.0")
    print("=" * 80)
    print()
    
    analyzer = FluxWMSAnalyzer()
    
    # 使用抓包的示例数据进行分析
    print("[*] 使用抓包数据进行分析演示")
    print()
    
    # TORCS001
    torcs001 = "MzQzODJjMzUzMDJjMzQzODJjMzQzODJjMzUzMDJjMzUzNzJjMzkzNTJjMzkzNTJjMzkzNTJjMzkzNTJjMzkzNTJjMzQzOTJjMzUzNTJjMzUzNTJjMzUzMzJjMzUzMDJjMzUzMDJjMzQzOTJjMzUzMTJjMzUzMjJjMzUzMzJjMzUzMDJjMzUzNDJjMzUzMQ=="
    analyzer.analyze_torcs001(torcs001)
    
    # TORCS002
    torcs002 = "1775221989530"
    analyzer.analyze_torcs002(torcs002)
    
    # TORCS003
    torcs003 = "74ff824a96a564511cb515f829c22a84"
    analyzer.analyze_torcs003(torcs003)
    
    # RCTS 参数（部分示例）
    rcts_params = {
        'RCTS001': '-77,-76,-74,152',
        'RCTS004': '-57%2C-108%2C-94%2C-101%2C-94%2C-92%2C-109%2C-57%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C40%2C82%2C82%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-74%2C-69%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C40%2C82%2C82%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-74%2C-69%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C38%2C117%2C86%2C35%2C117%2C88%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-75%2C-69%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C38%2C117%2C86%2C35%2C117%2C88%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-75%2C-69%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C40%2C81%2C86%2C38%2C119%2C92%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-76%2C-69%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C40%2C81%2C86%2C38%2C119%2C92%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-76%2C-69%2C-59%2C36%2C105%2C135%2C37%2C94%2C91%2C38%2C119%2C92%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-77%2C-69%2C-59%2C36%2C105%2C135%2C37%2C94%2C91%2C38%2C119%2C92%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-77%2C-69%2C-59%2C39%2C121%2C139%2C37%2C131%2C128%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-78%2C-69%2C-59%2C39%2C121%2C139%2C37%2C131%2C128%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-78%2C-69%2C-59%2C40%2C81%2C121%2C39%2C82%2C121%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-79%2C-69%2C-59%2C40%2C81%2C121%2C39%2C82%2C121%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-79%2C-57%2C-95%2C-107%2C-104%2C-102%2C-57%2C-111%2C-120%2C39%2C104%2C127%2C38%2C108%2C84%2C37%2C81%2C99%2C38%2C119%2C92%2C-74%2C-57%2C-144%2C-129%2C-126%2C-139%2C-126%2C-57%2C-74%2C-86%2C-74%2C-57%2C-90%2C-103%2C-93%2C-57%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C38%2C117%2C86%2C35%2C117%2C88%2C-59%2C-57%2C-87%2C-86%2C-57%2C-57%2C-64%2C-75%2C-73%2C-75%2C-79%2C-70%2C-73%2C-77%2C-70%2C-73%2C-75%2C-64%2C-57%2C-57%2C-57%2C-57%2C-61%2C-60%2C-74%2C-61%2C-60%2C-74%2C-73%2C-73%2C-61%2C-60%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-74%2C-61%2C-60%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-74%2C-61%2C-60%2C6798'
    }
    analyzer.analyze_rcts(rcts_params)
    
    # 响应数据（示例）
    response_sample = "YESNO$FV$Y$FF$MESSAGETEXT$FV$Get Record Successfully. Return 100 Records.$FF$ROWCOUNT$FV$100$FF$"
    analyzer.analyze_response(response_sample)
    
    # 保存分析结果
    analyzer.save_analysis()
    
    # 生成代码
    analyzer.generate_python_code()
    
    print("\n" + "=" * 80)
    print("分析完成！")
    print("=" * 80)
    print("\n下一步:")
    print("  1. 使用 dnSpy 反编译 fluxWMS.exe")
    print("  2. 找到加密算法的实现")
    print("  3. 用 Python 实现相同的算法")
    print("  4. 更新爬虫脚本")


if __name__ == '__main__':
    main()
