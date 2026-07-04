import requests
import base64
import hashlib
import time
import csv
from datetime import datetime
import json

class FluxWMSSpider:
    def __init__(self):
        self.base_url = "http://wms.toread.com.cn:18686"
        self.session = requests.Session()
        
    def generate_md5_sign(self, *args):
        """生成 MD5 签名"""
        sign_str = "".join(str(arg) for arg in args)
        return hashlib.md5(sign_str.encode('utf-8')).hexdigest()
    
    def encode_user_info(self, username, password):
        """编码用户信息为 Base64"""
        # 格式可能是：username:password:timestamp 或其他格式
        user_info = f"{username}:{password}:{int(time.time())}"
        return base64.b64encode(user_info.encode('utf-8')).decode('utf-8')
    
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
                
            # 解析成功标志
            if '$YESNO$' in part:
                if '$YESNO$FV$Y$FF$' in part:
                    result['success'] = True
                else:
                    result['success'] = False
                    
            # 解析消息
            if '$MESSAGE' in part or '$MESSAGETEXT$' in part:
                try:
                    msg_start = part.find('$FV$') + 4
                    msg_end = part.find('$FF$', msg_start)
                    if msg_end == -1:
                        msg_end = len(part)
                    result['message'] = part[msg_start:msg_end]
                except:
                    pass
                    
            # 解析记录数
            if '$ROWCOUNT$' in part:
                try:
                    count_start = part.find('$FV$', part.find('$ROWCOUNT$')) + 4
                    count_end = part.find('$FF$', count_start)
                    if count_end == -1:
                        count_end = len(part)
                    result['row_count'] = int(part[count_start:count_end])
                except:
                    pass
            
            # 解析列名
            if '$COLUMNNAME' in part:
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
                    row = {
                        'code1': fields[0] if len(fields) > 0 else '',
                        'code2': fields[1] if len(fields) > 1 else '',
                        'datetime1': fields[2] if len(fields) > 2 else '',
                        'datetime2': fields[3] if len(fields) > 3 else '',
                        'num1': fields[4] if len(fields) > 4 else '',
                        'num2': fields[5] if len(fields) > 5 else '',
                        'short_code1': fields[6] if len(fields) > 6 else '',
                        'short_code2': fields[7] if len(fields) > 7 else '',
                        'name1': fields[8] if len(fields) > 8 else '',
                        'name2': fields[9] if len(fields) > 9 else '',
                        'index': fields[10] if len(fields) > 10 else ''
                    }
                    result['data'].append(row)
        
        return result
    
    def query_with_login(self, username=None, password=None):
        """
        查询数据（需要登录）
        
        注意：这个方法需要你提供 fluxWMS 的账号密码
        如果没有账号密码，需要在 fluxWMS 程序中操作一次，然后重新抓包获取新参数
        """
        url = f"{self.base_url}/fluxWmsV3Serv/sqlquery.do?reqvar=sqlQueryV1"
        
        # 如果没有账号密码，使用示例参数
        if not username or not password:
            print("[!] 未提供账号密码，使用示例参数（可能失败）")
            # 这里需要使用 fluxWMS 程序实际使用的加密参数
            # 由于参数是加密的，需要反编译程序或重新抓包
            return None
        
        # 生成请求参数
        timestamp = str(int(time.time() * 1000))
        user_info_b64 = self.encode_user_info(username, password)
        md5_sign = self.generate_md5_sign(username, password, timestamp)
        
        params = {
            'TORCS001': user_info_b64,
            'TORCS002': timestamp,
            'TORCS003': md5_sign,
            # 其他加密参数需要根据实际程序生成
            # 这里需要反编译 fluxWMS.exe 找到加密算法
        }
        
        headers = {
            'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
            'User-Agent': 'Jakarta Commons-HttpClient/3.1',
            'Host': 'wms.toread.com.cn:18686'
        }
        
        try:
            response = self.session.post(url, data=params, headers=headers, timeout=30)
            
            if response.status_code == 200:
                result = self.parse_response(response.text)
                return result
            else:
                print(f"[-] 请求失败，状态码：{response.status_code}")
                return None
                
        except Exception as e:
            print(f"[-] 异常：{e}")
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


def main():
    print("=" * 80)
    print("fluxWMS 数据爬虫 v2.0 - 需要账号密码")
    print("=" * 80)
    print()
    
    spider = FluxWMSSpider()
    
    # 提示用户输入账号密码
    print("[*] 请提供 fluxWMS 的账号密码")
    print("    如果没有账号密码，需要在 fluxWMS 程序中操作一次并重新抓包")
    print()
    
    # 从用户输入获取账号密码
    try:
        username = input("请输入用户名：").strip()
        password = input("请输入密码：").strip()
        
        if not username or not password:
            print("[-] 用户名或密码不能为空")
            return
    except:
        # 如果无法输入，使用默认值（会失败）
        username = "test"
        password = "test"
    
    print()
    print("[*] 正在查询数据...")
    print("-" * 80)
    
    result = spider.query_with_login(username, password)
    
    if result and result['success']:
        print(f"\n[✓] {result['message']}")
        print(f"[✓] 返回 {result['row_count']} 条记录")
        print(f"[✓] 解析到 {len(result['data'])} 条数据")
        
        # 显示前几条数据
        if result['data']:
            print(f"\n[数据预览]:")
            print("=" * 100)
            for i, row in enumerate(result['data'][:3], 1):
                print(f"\n[记录 {i}]")
                for k, v in row.items():
                    print(f"  {k}: {v}")
            print("=" * 100)
        
        # 保存数据
        save = input("\n是否保存数据到 CSV？(y/n): ").strip().lower()
        if save == 'y':
            spider.save_to_csv(result)
        
        print(f"\n[✓] 完成！")
    else:
        print("\n[×] 获取数据失败")
        print("\n可能的原因:")
        print("  1. 账号密码错误")
        print("  2. 参数加密算法未知")
        print("  3. 需要重新抓包获取最新参数")
        print("\n建议:")
        print("  1. 使用 fluxWMS 程序登录")
        print("  2. 用 Wireshark 重新抓包")
        print("  3. 复制新的请求参数到脚本中")


if __name__ == '__main__':
    main()
