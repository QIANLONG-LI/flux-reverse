import requests
import base64
import hashlib
import time
import csv
from datetime import datetime

class FluxWMSSpider:
    def __init__(self):
        self.base_url = "http://wms.toread.com.cn:18686"
        self.session = requests.Session()
        self.session_id = None
        
    def decode_base64(self, encoded_str):
        """解码 Base64"""
        try:
            decoded = base64.b64decode(encoded_str).decode('utf-8')
            return decoded
        except:
            return encoded_str
    
    def parse_response(self, response_text):
        """解析响应数据"""
        result = {
            'success': False,
            'message': '',
            'row_count': 0,
            'data': [],
            'columns': []
        }
        
        # 分割响应
        parts = response_text.split('$RR$')
        
        for part in parts:
            if not part.strip():
                continue
                
            # 解析元数据
            if '$YESNO$' in part:
                if '$YESNO$FV$Y$FF$' in part:
                    result['success'] = True
                else:
                    result['success'] = False
                    
            if '$MESSAGE' in part or '$MESSAGETEXT$' in part:
                try:
                    msg_start = part.find('$FV$') + 4
                    msg_end = part.find('$FF$', msg_start)
                    if msg_end == -1:
                        msg_end = len(part)
                    result['message'] = part[msg_start:msg_end]
                except Exception as e:
                    result['message'] = f"解析失败：{e}"
                    
            if '$ROWCOUNT$' in part:
                try:
                    count_start = part.find('$FV$', part.find('$ROWCOUNT$')) + 4
                    count_end = part.find('$FF$', count_start)
                    if count_end == -1:
                        count_end = len(part)
                    result['row_count'] = int(part[count_start:count_end])
                except:
                    pass
            
            # 解析列名（如果有）
            if '$COLUMNNAME' in part:
                # 提取列名
                col_num = 1
                while f'$COLUMNNAME{col_num}$' in part:
                    try:
                        col_start = part.find(f'$COLUMNNAME{col_num}$') + len(f'$COLUMNNAME{col_num}$')
                        col_end = part.find('$FF$', col_start)
                        if col_end == -1:
                            col_end = len(part)
                        col_name = part[col_start:col_end]
                        result['columns'].append(col_name)
                        col_num += 1
                    except:
                        break
            
            # 解析数据行
            field_count = part.count('$FF$')
            if field_count >= 8:
                fields = part.split('$FF$')
                fields = [f.replace('$FV$', '').strip() for f in fields if f.strip()]
                
                if len(fields) >= 8:
                    # 根据数据推测字段含义
                    row = {}
                    
                    # 前两个字段通常是 ID 或编码
                    if len(fields) > 0:
                        row['code1'] = fields[0]
                    if len(fields) > 1:
                        row['code2'] = fields[1]
                    
                    # 第 3-4 个字段通常是日期时间
                    if len(fields) > 2:
                        row['datetime1'] = fields[2]
                    if len(fields) > 3:
                        row['datetime2'] = fields[3]
                    
                    # 第 5-6 个字段通常是数字
                    if len(fields) > 4:
                        row['num1'] = fields[4]
                    if len(fields) > 5:
                        row['num2'] = fields[5]
                    
                    # 第 7-8 个字段通常是代码
                    if len(fields) > 6:
                        row['short_code1'] = fields[6]
                    if len(fields) > 7:
                        row['short_code2'] = fields[7]
                    
                    # 第 9-10 个字段通常是名称
                    if len(fields) > 8:
                        row['name1'] = fields[8]
                    if len(fields) > 9:
                        row['name2'] = fields[9]
                    
                    # 最后一个是序号
                    if len(fields) > 10:
                        row['index'] = fields[10]
                    
                    result['data'].append(row)
        
        return result
    
    def generate_request_params(self):
        """生成请求参数（使用抓包的参数）"""
        # 从 Wireshark 抓包中复制的参数
        params = {
            'RCTS001': '-77,-76,-74,152',
            'RCTS005': '-103,78',
            'RCTS006': '-75,-73,-75,-79,-73,-77,-73,-76,-75,-74,-74,-76,-73,-82,-73,-73,-73,-78,-76,-73,-122,-141,-74,-82,-75,-74,-79,-81,-73,-73,-74,-73,-73,-77,1822',
            'RCTS007': '-74,-82,-75,-71,-74,-79,-81,-71,-74,-71,-77,554',
            'RCTS008': '-140,-138,-133,-138,-142,-126,-139,-146,902',
            'RCTS009': '-140,-138,-133,-106,-142,-126,-139,-146,-111,-74,1005',
            'RCTS010': '-126,-145,-124,-142,-141,-126,-106,-142,-126,-139,-146,-91,-146,-108,-138,-133,1679',
            'RCTS011': '-73,-75,-73,-73,-75,-82,301',
            'RCTS012': '-92,-103,145',
            'RCTS013': '-112,-102,-108,247',
            'RCTS014': '',
            'RCTS015': '',
            'RCTS016': '-111,-75,136',
            'RCTS017': '-114,89',
            'RCTS018': '-103,78',
            'RCTS019': '-103,78',
            'RCTS020': '-96,-91,-100,212',
            # 主要的加密数据
            'RCTS004': '-57%2C-108%2C-94%2C-101%2C-94%2C-92%2C-109%2C-57%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C40%2C82%2C82%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-74%2C-69%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C40%2C82%2C82%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-74%2C-69%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C38%2C117%2C86%2C35%2C117%2C88%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-75%2C-69%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C38%2C117%2C86%2C35%2C117%2C88%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-75%2C-69%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C40%2C81%2C86%2C38%2C119%2C92%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-76%2C-69%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C40%2C81%2C86%2C38%2C119%2C92%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-76%2C-69%2C-59%2C36%2C105%2C135%2C37%2C94%2C91%2C38%2C119%2C92%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-77%2C-69%2C-59%2C36%2C105%2C135%2C37%2C94%2C91%2C38%2C119%2C92%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-77%2C-69%2C-59%2C39%2C121%2C139%2C37%2C131%2C128%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-78%2C-69%2C-59%2C39%2C121%2C139%2C37%2C131%2C128%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-78%2C-69%2C-59%2C40%2C81%2C121%2C39%2C82%2C121%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-79%2C-69%2C-59%2C40%2C81%2C121%2C39%2C82%2C121%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-79%2C-57%2C-95%2C-107%2C-104%2C-102%2C-57%2C-111%2C-120%2C39%2C104%2C127%2C38%2C108%2C84%2C37%2C81%2C99%2C38%2C119%2C92%2C-74%2C-57%2C-144%2C-129%2C-126%2C-139%2C-126%2C-57%2C-74%2C-86%2C-74%2C-57%2C-90%2C-103%2C-93%2C-57%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C38%2C117%2C86%2C35%2C117%2C88%2C-59%2C-57%2C-87%2C-86%2C-57%2C-57%2C-64%2C-75%2C-73%2C-75%2C-79%2C-70%2C-73%2C-77%2C-70%2C-73%2C-75%2C-64%2C-57%2C-57%2C-57%2C-57%2C-61%2C-60%2C-74%2C-61%2C-60%2C-74%2C-73%2C-73%2C-61%2C-60%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-74%2C-61%2C-60%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-74%2C-61%2C-60%2C6798'
        }
        
        # 时间戳
        params['TORCS002'] = str(int(time.time() * 1000))
        
        # Base64 编码的用户信息
        params['TORCS001'] = 'MzQzODJjMzUzMDJjMzQzODJjMzQzODJjMzUzMDJjMzUzNzJjMzkzNTJjMzkzNTJjMzkzNTJjMzkzNTJjMzkzNTJjMzQzOTJjMzUzNTJjMzUzNTJjMzUzMzJjMzUzMDJjMzUzMDJjMzQzOTJjMzUzMTJjMzUzMjJjMzUzMzJjMzUzMDJjMzUzNDJjMzUzMQ=='
        
        # MD5 签名
        params['TORCS003'] = '74ff824a96a564511cb515f829c22a84'
        
        return params
    
    def query_data(self):
        """查询数据"""
        url = f"{self.base_url}/fluxWmsV3Serv/sqlquery.do?reqvar=sqlQueryV1"
        
        # 使用抓包的参数
        params = self.generate_request_params()
        
        headers = {
            'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
            'User-Agent': 'Jakarta Commons-HttpClient/3.1',
            'Host': 'wms.toread.com.cn:18686'
        }
        
        try:
            print(f"[*] 正在发送请求到：{url}")
            print(f"[*] 参数数量：{len(params)}")
            
            response = self.session.post(url, data=params, headers=headers, timeout=30)
            
            print(f"[*] 响应状态码：{response.status_code}")
            print(f"[*] 响应长度：{len(response.text)}")
            
            if response.status_code == 200:
                print(f"[+] 请求成功!")
                
                # 检查是否有 Set-Cookie
                if 'Set-Cookie' in response.headers:
                    self.session_id = response.headers.get('Set-Cookie')
                    print(f"[*] SessionID: {self.session_id[:50]}...")
                
                # 解析响应
                result = self.parse_response(response.text)
                
                if result['success']:
                    print(f"\n[✓] {result['message']}")
                    print(f"[✓] 返回 {result['row_count']} 条记录")
                    print(f"[✓] 解析到 {len(result['data'])} 条数据")
                    
                    # 显示列名
                    if result['columns']:
                        print(f"\n[列名]: {', '.join(result['columns'])}")
                    
                    # 显示前 5 条数据
                    if result['data']:
                        print(f"\n[前 5 条数据预览]:")
                        print("=" * 100)
                        for i, row in enumerate(result['data'][:5], 1):
                            print(f"\n[记录 {i}]")
                            for k, v in row.items():
                                print(f"  {k}: {v}")
                        print("=" * 100)
                    
                    return result
                else:
                    print(f"[-] 请求失败：{result['message']}")
                    return None
            else:
                print(f"[-] 请求失败，状态码：{response.status_code}")
                print(f"[-] 响应内容：{response.text[:200]}")
                return None
                
        except requests.exceptions.Timeout:
            print("[-] 请求超时")
            return None
        except requests.exceptions.ConnectionError as e:
            print(f"[-] 连接错误：{e}")
            return None
        except Exception as e:
            print(f"[-] 异常：{e}")
            import traceback
            traceback.print_exc()
            return None
    
    def save_to_csv(self, data, filename=None):
        """保存数据到 CSV"""
        if not data or 'data' not in data:
            print("[-] 没有数据可保存")
            return None
        
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'fluxwms_data_{timestamp}.csv'
        
        rows = data['data']
        
        if not rows:
            print("[-] 数据为空")
            return None
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.DictWriter(f, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(rows)
            
            print(f"\n[✓] 数据已保存到：{filename}")
            print(f"[✓] 共保存 {len(rows)} 条记录")
            return filename
        except Exception as e:
            print(f"[-] 保存失败：{e}")
            return None
    
    def decode_torcs001(self):
        """解码 TORCS001 参数"""
        encoded = 'MzQzODJjMzUzMDJjMzQzODJjMzQzODJjMzUzMDJjMzUzNzJjMzkzNTJjMzkzNTJjMzkzNTJjMzkzNTJjMzkzNTJjMzQzOTJjMzUzNTJjMzUzNTJjMzUzMzJjMzUzMDJjMzUzMDJjMzQzOTJjMzUzMTJjMzUzMjJjMzUzMzJjMzUzMDJjMzUzNDJjMzUzMQ=='
        
        try:
            decoded = base64.b64decode(encoded).decode('utf-8')
            print(f"\n[TORCS001 解码结果]:")
            print(f"  原始：{encoded}")
            print(f"  解码：{decoded}")
            return decoded
        except Exception as e:
            print(f"[-] 解码失败：{e}")
            return encoded


def main():
    print("=" * 80)
    print("fluxWMS 数据爬虫 v1.0")
    print("=" * 80)
    print()
    
    spider = FluxWMSSpider()
    
    # 解码 TORCS001
    print("[*] 步骤 1: 解码用户信息")
    print("-" * 80)
    spider.decode_torcs001()
    print()
    
    # 查询数据
    print("[*] 步骤 2: 查询数据")
    print("-" * 80)
    result = spider.query_data()
    
    if result and result['success']:
        # 保存到 CSV
        print("\n[*] 步骤 3: 保存数据")
        print("-" * 80)
        filename = spider.save_to_csv(result)
        
        if filename:
            print(f"\n[✓] 完成！")
            print(f"[✓] 共获取 {len(result['data'])} 条数据")
            print(f"[✓] 保存到：{filename}")
            print("\n" + "=" * 80)
        else:
            print("\n[-] 保存失败")
    else:
        print("\n[×] 获取数据失败")
        print("\n提示：参数可能已过期，需要重新抓包或使用 fluxWMS 程序生成新参数")


if __name__ == '__main__':
    main()
