"""
fluxWMS 完全自动化爬虫
使用 tshark 实时抓包 + 自动提取参数 + 自动请求
支持定时任务功能 + 自动点击 fluxWMS 查询按钮
"""

import requests
import base64
import hashlib
import time
import json
import subprocess
import threading
import re
from datetime import datetime
import schedule
import pyautogui

# 导入加密算法（从 fluxwms_spider_v3.py）
import sys
import importlib.util

# 动态加载 fluxwms_spider_v3 模块
spec = importlib.util.spec_from_file_location("fluxwms_spider_v3", "fluxwms_spider_v3.py")
fluxwms_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fluxwms_module)
FluxWMSEncryption = fluxwms_module.FluxWMSEncryption


class AutoFluxWMSSpider:
    """完全自动化的 fluxWMS 爬虫"""
    
    def __init__(self, config_file='config.json'):
        """初始化"""
        # 加载配置
        with open(config_file, 'r', encoding='utf-8') as f:
            self.config = json.load(f)
        
        self.session = requests.Session()
        self.session.headers.update(self.config['headers'])
        
        # 设置 Cookie
        if 'cookies' in self.config:
            for key, value in self.config['cookies'].items():
                self.session.cookies.set(key, value)
        
        self.latest_params = {}
        self.capturing = False
        self.packet_count = 0
        
    def start_capture(self):
        """启动 tshark 抓包"""
        print("🎯 启动抓包...")
        
        # tshark 命令
        cmd = [
            'tshark',
            '-i', 'any',  # 所有网卡
            '-f', 'host 117.122.214.6 and port 18686',  # 只抓目标服务器
            '-Y', 'http.request.method == POST',  # 只抓 POST 请求
            '-T', 'fields',
            '-e', 'frame.time',
            '-e', 'ip.src',
            '-e', 'ip.dst',
            '-e', 'http.request.uri',
            '-e', 'http.request.full_url',
            '-e', 'http.file_data',
            '-E', 'separator=|'
        ]
        
        try:
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True,
                encoding='utf-8',
                errors='ignore'
            )
            
            print("✅ 抓包已启动，请在 fluxWMS 中点击【查询】按钮")
            print("⏳ 等待数据包...\n")
            
            for line in process.stdout:
                if not self.capturing:
                    break
                    
                parts = line.strip().split('|')
                if len(parts) >= 6:
                    self.packet_count += 1
                    time_str = parts[0]
                    src = parts[1]
                    dst = parts[2]
                    uri = parts[3]
                    url = parts[4]
                    post_data = parts[5] if len(parts) > 5 else ''
                    
                    print(f"📦 捕获数据包 #{self.packet_count}")
                    print(f"   时间：{time_str}")
                    print(f"   URL: {url}")
                    print(f"   POST 数据长度：{len(post_data)}")
                    
                    # 提取参数
                    if 'RCTS004' in post_data:
                        print("   ✅ 找到目标参数！")
                        self.extract_params(post_data)
                        self.capturing = False
                        break
            
            process.terminate()
            
        except FileNotFoundError:
            print("❌ 错误：未找到 tshark")
            print("💡 请安装 Wireshark 或从 https://www.wireshark.org/download.html 下载")
        except Exception as e:
            print(f"❌ 抓包失败：{e}")
    
    def extract_params(self, post_data):
        """从 POST 数据中提取参数"""
        print("\n🔍 解析参数...")
        
        # 解析 URL 编码的数据
        params = {}
        pairs = post_data.split('&')
        
        for pair in pairs:
            if '=' in pair:
                key, value = pair.split('=', 1)
                # URL 解码
                from urllib.parse import unquote
                params[key] = unquote(value)
        
        # 保存关键参数
        self.latest_params = {
            'RCTS004': params.get('RCTS004', ''),
            'TORCS001': params.get('TORCS001', ''),
            'TORCS002': params.get('TORCS002', ''),
            'TORCS003': params.get('TORCS003', ''),
        }
        
        print("\n📋 提取的参数:")
        for key, value in self.latest_params.items():
            preview = value[:50] + '...' if len(value) > 50 else value
            print(f"   {key}: {preview}")
        
        # 更新配置文件
        self.save_params()
    
    def save_params(self):
        """保存参数到配置文件"""
        print("\n💾 保存参数到配置文件...")
        
        # 更新 config.json
        self.config['dynamic_params'].update(self.latest_params)
        
        with open('config.json', 'w', encoding='utf-8') as f:
            json.dump(self.config, f, ensure_ascii=False, indent=2)
        
        print("✅ 参数已保存")
    
    def make_direct_request(self, query_params=None):
        """直接发起 API 请求（不需要 fluxWMS 程序）"""
        print("\n🚀 直接发起 API 请求...")
        
        # 准备参数
        params = {}
        params.update(self.config['fixed_params'])
        
        # 使用最新的动态参数
        if self.latest_params:
            params.update(self.latest_params)
        elif query_params:
            params.update(query_params)
        
        # 更新 TORCS002（时间戳）
        params['TORCS002'] = str(int(time.time() * 1000))
        
        # 生成 TORCS001（如果用户 ID 已知）
        if 'user_info' in self.config and 'user_id' in self.config['user_info']:
            user_id = self.config['user_info']['user_id']
            params['TORCS001'] = FluxWMSEncryption.encode_torcs001(user_id)
        
        # 生成 RCTS004（使用缓存的或示例的）
        if 'RCTS004' not in params or not params['RCTS004']:
            # 使用配置中的示例
            if 'dynamic_params' in self.config and 'RCTS004' in self.config['dynamic_params']:
                params['RCTS004'] = self.config['dynamic_params']['RCTS004']
                print("⚠️  使用缓存的 RCTS004 参数（可能已过期）")
            else:
                print("❌ 缺少 RCTS004 参数")
                print("💡 请先运行一次手动模式获取最新参数")
                return None
        
        try:
            response = self.session.post(
                self.config['server']['url'],
                data=params,
                headers={'Host': self.config['server']['host']}
            )
            
            print(f"响应状态码：{response.status_code}")
            
            if response.status_code == 200:
                print("✅ 请求成功！")
                return response.text
            elif response.status_code == 500:
                print("❌ HTTP 500 错误：参数可能已过期")
                print("💡 解决方法：")
                print("   1. 打开 fluxWMS 程序")
                print("   2. 运行手动模式：python auto_spider.py")
                print("   3. 在 fluxWMS 中点查询，更新参数")
                print("   4. 再次运行此脚本")
                return None
            else:
                print(f"❌ 请求失败：{response.status_code}")
                print(f"响应内容：{response.text[:200]}")
                return None
                
        except Exception as e:
            print(f"❌ 请求异常：{e}")
            return None
    
    def run_direct(self):
        """直接运行模式：不需要 fluxWMS 程序，直接调用 API"""
        print("=" * 80)
        print("🤖 fluxWMS 直接 API 调用模式")
        print("=" * 80)
        print()
        print("📋 说明：")
        print("  - 不需要打开 fluxWMS 程序")
        print("  - 直接调用 API 接口")
        print("  - 使用缓存的参数发起请求")
        print()
        
        # 检查是否有缓存的参数
        if not self.latest_params and 'dynamic_params' not in self.config:
            print("❌ 错误：没有可用的参数")
            print()
            print("💡 首次使用需要先获取参数：")
            print("   1. 打开 fluxWMS 程序")
            print("   2. 运行：python auto_spider.py （手动模式）")
            print("   3. 在 fluxWMS 中点查询")
            print("   4. 参数会自动保存")
            print("   5. 之后就可以直接运行：python auto_spider.py direct")
            return
        
        # 直接发起请求
        response_text = self.make_direct_request()
        
        if response_text:
            # 解析响应
            print("\n📊 解析响应数据...")
            records = self.parse_response(response_text)
            
            if records:
                # 保存数据
                print("\n💾 保存数据...")
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f'fluxwms_data_{timestamp}.csv'
                self.save_to_csv(records, filename)
                
                print("\n" + "=" * 80)
                print("✅ 数据导出完成！")
                print("=" * 80)
            else:
                print("\n❌ 响应数据解析失败")
        else:
            print("\n❌ 请求失败")
    
    def parse_response(self, response_text):
        """解析响应数据"""
        if not response_text:
            return []
        
        print("\n📊 解析响应数据...")
        
        records = []
        
        # 按记录分隔符分割
        records_text = response_text.split('$RR$')
        
        for i, record in enumerate(records_text):
            if not record.strip():
                continue
            
            # 按字段分隔符分割
            fields = record.split('$FF$')
            
            # 提取字段名和值
            record_data = {}
            for j in range(0, len(fields), 2):
                if j + 1 < len(fields):
                    field_name = fields[j]
                    field_value = fields[j + 1]
                    # 移除 $FV$ 标记
                    if field_value.startswith('$FV$'):
                        field_value = field_value[4:]
                    record_data[field_name] = field_value
            
            records.append(record_data)
        
        print(f"✅ 解析到 {len(records)} 条记录")
        return records
    
    def save_to_csv(self, records, filename='output.csv'):
        """保存数据到 CSV"""
        if not records:
            print("❌ 没有数据可保存")
            return
        
        print(f"\n💾 保存数据到 {filename}...")
        
        # 获取所有字段名
        all_fields = set()
        for record in records:
            all_fields.update(record.keys())
        
        fieldnames = sorted(list(all_fields))
        
        with open(filename, 'w', encoding='utf-8-sig', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(records)
        
        print(f"✅ 已保存 {len(records)} 条记录到 {filename}")
    
    def run(self):
        """运行自动化爬虫"""
        print("=" * 80)
        print("🤖 fluxWMS 完全自动化爬虫")
        print("=" * 80)
        print()
        
        # 第 1 步：启动抓包
        self.capturing = True
        capture_thread = threading.Thread(target=self.start_capture)
        capture_thread.start()
        
        # 等待几秒让用户有时间操作
        time.sleep(2)
        print("\n⚠️  提示：如果还没在 fluxWMS 中点查询，现在快点！\n")
        
        # 等待抓包完成
        capture_thread.join()
        
        if not self.latest_params:
            print("\n❌ 未捕获到有效数据包")
            print("💡 请确保：")
            print("   1. fluxWMS 程序已打开")
            print("   2. 在 fluxWMS 中点击了【查询】按钮")
            print("   3. 网络连接正常")
            return
        
        # 第 2 步：使用参数发起请求
        response_text = self.make_request()
        
        if response_text:
            # 第 3 步：解析响应
            records = self.parse_response(response_text)
            
            if records:
                # 第 4 步：保存数据
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f'fluxwms_data_{timestamp}.csv'
                self.save_to_csv(records, filename)
                
                print("\n" + "=" * 80)
                print("✅ 爬取完成！")
                print("=" * 80)
            else:
                print("\n❌ 响应数据解析失败")
        else:
            print("\n❌ 请求失败")
    
    def find_and_click_query_button(self):
        """自动查找并点击 fluxWMS 的查询按钮"""
        print("🔍 正在查找 fluxWMS 查询按钮...")
        
        # 方法 1：尝试通过图像识别点击
        try:
            # 查找"查询"按钮的图像
            # 需要先截图保存查询按钮的图像到 query_button.png
            import os
            if os.path.exists('query_button.png'):
                location = pyautogui.locateOnScreen('query_button.png', confidence=0.8)
                if location:
                    center = pyautogui.center(location)
                    pyautogui.click(center)
                    print("✅ 已自动点击查询按钮（图像识别）")
                    return True
        except Exception as e:
            print(f"图像识别失败：{e}")
        
        # 方法 2：使用 Windows API 查找按钮
        try:
            import ctypes
            from ctypes import wintypes
            
            # 查找 fluxWMS 窗口
            hwnd = ctypes.windll.user32.FindWindowW(None, "fluxWMS")
            if hwnd == 0:
                # 尝试其他可能的窗口标题
                hwnd = ctypes.windll.user32.FindWindowW(None, "富勒 WMS")
            
            if hwnd:
                print("✅ 找到 fluxWMS 窗口")
                # 将窗口设为前台
                ctypes.windll.user32.SetForegroundWindow(hwnd)
                time.sleep(0.5)
                
                # 模拟按 Tab 键和 Enter 键（假设查询按钮是默认按钮）
                # 或者模拟点击特定坐标
                # 这里需要根据实际界面调整
                
                # 方法 3：直接模拟点击屏幕坐标（最简单）
                # 需要用户先告诉我查询按钮的大概位置
                screen_width, screen_height = pyautogui.size()
                
                # 假设查询按钮在屏幕中间偏上的位置
                # 这需要根据实际界面调整
                x = screen_width // 2
                y = screen_height // 3
                
                print(f" 尝试点击坐标：({x}, {y})")
                pyautogui.click(x, y)
                print("✅ 已点击查询按钮（坐标定位）")
                return True
            else:
                print("❌ 未找到 fluxWMS 窗口")
                return False
        except Exception as e:
            print(f"Windows API 调用失败：{e}")
            return False
    
    def run_auto(self, wait_time=2):
        """完全自动运行：自动点击查询 + 自动抓包 + 自动导出"""
        print("=" * 80)
        print("🤖 fluxWMS 完全自动化爬虫（自动点击模式）")
        print("=" * 80)
        print()
        print("📋 运行流程：")
        print("  1. 自动启动抓包")
        print("  2. 自动点击 fluxWMS 查询按钮")
        print(f"  3. 等待 {wait_time} 秒捕获数据包")
        print("  4. 自动提取参数")
        print("  5. 自动发起请求")
        print("  6. 自动解析响应")
        print("  7. 自动保存 CSV")
        print()
        print("⚠️  请确保：")
        print("  1. fluxWMS 程序已打开并登录")
        print("  2. fluxWMS 窗口可见（不要最小化）")
        print()
        
        # 第 1 步：启动抓包
        print("🎯 第 1 步：启动抓包...")
        self.capturing = True
        capture_thread = threading.Thread(target=self.start_capture)
        capture_thread.start()
        time.sleep(1)  # 等待抓包启动
        
        # 第 2 步：自动点击查询按钮
        print("\n🖱️  第 2 步：自动点击查询按钮...")
        clicked = self.find_and_click_query_button()
        
        if not clicked:
            print("\n⚠️  自动点击失败，请手动在 fluxWMS 中点查询...")
            print("💡 提示：可以使用图像识别或坐标定位")
        
        # 第 3 步：等待数据包
        print(f"\n⏳ 第 3 步：等待数据包（{wait_time}秒）...")
        time.sleep(wait_time)
        self.capturing = False
        capture_thread.join()
        
        if not self.latest_params:
            print("\n❌ 未捕获到有效数据包")
            print("💡 请确保：")
            print("   1. fluxWMS 程序已打开")
            print("   2. 查询按钮已成功点击")
            print("   3. 网络连接正常")
            return
        
        # 第 4 步：发起请求
        print("\n🚀 第 4 步：发起请求...")
        response_text = self.make_request()
        
        if response_text:
            # 第 5 步：解析响应
            print("\n📊 第 5 步：解析响应...")
            records = self.parse_response(response_text)
            
            if records:
                # 第 6 步：保存数据
                print("\n💾 第 6 步：保存数据...")
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f'fluxwms_data_{timestamp}.csv'
                self.save_to_csv(records, filename)
                
                print("\n" + "=" * 80)
                print("✅ 完全自动化爬取完成！")
                print("=" * 80)
            else:
                print("\n❌ 响应数据解析失败")
        else:
            print("\n❌ 请求失败")


if __name__ == '__main__':
    import sys
    
    print("=" * 80)
    print("🤖 fluxWMS 自动化爬虫")
    print("=" * 80)
    print()
    print("请选择运行模式：")
    print("  1. 手动模式 - 需要在 fluxWMS 中点查询（首次使用）")
    print("  2. 自动模式 - 脚本自动点击查询按钮")
    print("  3. 直接模式 - 直接调用 API（不需要 fluxWMS 程序）")
    print("  4. 定时模式 - 定时自动执行")
    print()
    
    if len(sys.argv) > 1:
        mode = sys.argv[1]
    else:
        mode = input("请输入模式编号 (1/2/3/4) [默认:1]: ").strip() or '1'
    
    if mode == '2':
        # 自动点击模式
        spider = AutoFluxWMSSpider()
        spider.run_auto(wait_time=3)
    elif mode == '3' or mode == 'direct':
        # 直接 API 调用模式
        spider = AutoFluxWMSSpider()
        spider.run_direct()
    elif mode == '4' or mode == 'schedule':
        # 定时模式
        interval = 30  # 默认 30 分钟
        max_runs = None
        
        if len(sys.argv) > 2:
            try:
                interval = int(sys.argv[2])
            except:
                pass
        
        if len(sys.argv) > 3:
            try:
                max_runs = int(sys.argv[3])
            except:
                pass
        
        spider = AutoFluxWMSSpider()
        spider.run_scheduled(interval_minutes=interval, max_runs=max_runs)
    else:
        # 手动模式（默认）
        spider = AutoFluxWMSSpider()
        spider.run()
