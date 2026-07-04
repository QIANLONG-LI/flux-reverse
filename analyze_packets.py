"""
Wireshark 抓包分析助手
自动从 .pcapng 文件中提取所有 HTTP POST 请求
找出所有可用的 API 接口
"""

import pyshark
import json
from urllib.parse import parse_qs
import sys

def analyze_pcapng(pcapng_file):
    """分析 pcapng 文件，提取所有 HTTP 请求"""
    
    print(f"📊 正在分析：{pcapng_file}")
    print("=" * 80)
    
    # 读取 pcapng 文件
    cap = pyshark.FileCapture(pcapng_file, display_filter='http.request.method == POST')
    
    requests = []
    
    for packet in cap:
        if hasattr(packet, 'http'):
            try:
                # 提取请求信息
                request = {
                    'time': packet.sniff_time,
                    'source': packet.ip.src,
                    'destination': packet.ip.dst,
                    'method': packet.http.request_method,
                    'uri': packet.http.request_uri,
                    'host': packet.http.host,
                    'full_url': f"http://{packet.http.host}{packet.http.request_uri}",
                }
                
                # 提取 POST 数据
                if hasattr(packet.http, 'data'):
                    request['post_data'] = packet.http.data
                
                requests.append(request)
                
                # 打印信息
                print(f"\n📍 发现请求:")
                print(f"   时间：{request['time']}")
                print(f"   URL: {request['full_url']}")
                print(f"   源地址：{request['source']}")
                print(f"   目标地址：{request['destination']}")
                
                if 'post_data' in request:
                    print(f"   POST 数据长度：{len(request['post_data'])}")
                    
            except Exception as e:
                continue
    
    cap.close()
    
    # 统计结果
    print("\n" + "=" * 80)
    print(f"📊 共发现 {len(requests)} 个 POST 请求")
    
    # 按 URL 分组统计
    url_counts = {}
    for req in requests:
        url = req['uri']
        url_counts[url] = url_counts.get(url, 0) + 1
    
    print("\n📋 接口统计:")
    for url, count in url_counts.items():
        print(f"   {url}: {count} 次")
    
    return requests


def extract_params(post_data):
    """从 POST 数据中提取参数"""
    params = {}
    
    # 解析 application/x-www-form-urlencoded
    if post_data:
        parsed = parse_qs(post_data)
        for key, values in parsed.items():
            params[key] = values[0] if values else ''
    
    return params


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("使用方法：python analyze_packets.py <抓包文件.pcapng>")
        print("示例：python analyze_packets.py capture.pcapng")
        sys.exit(1)
    
    pcapng_file = sys.argv[1]
    analyze_pcapng(pcapng_file)
