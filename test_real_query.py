# -*- coding: utf-8 -*-
"""
fluxWMS 爬虫 v3.1 - 真实环境测试脚本
测试查询和导出报表功能
"""

from fluxwms_spider_v3 import FluxWMSSpiderV3
import requests
import json
from datetime import datetime


def test_basic_query():
    """测试基本查询功能"""
    print("=" * 60)
    print("测试 1: 基本查询功能")
    print("=" * 60)
    
    # 创建爬虫实例（使用真实账号密码）
    spider = FluxWMSSpiderV3(
        user_id='020029',
        password='123456'  # 请替换为真实密码
    )
    
    # 准备查询参数
    request_data = {
        'servlet': 'CommonRequestServlet',
        'method': 'executeQuery',
        'function': '测试查询',
        'class_name': '',
        'class_method': '',
        'user_id': '020029',
        'database': 'wms_db',
        'language': 'zh_CN',
        'is_page_query': False,
        'is_to_utf8': True,
        'encoding': 'UTF-8'
    }
    
    # SQL 查询示例（请根据实际数据库调整）
    sql = "SELECT TOP 10 * FROM t_user"  # 查询前 10 条用户数据
    
    try:
        # 生成请求参数
        params = spider.generate_request_params(
            rcts004=sql,
            request_data=request_data
        )
        
        print(f"\n✓ 已生成 {len(params)} 个请求参数")
        print(f"  - RCTS001: {params['RCTS001']}")
        print(f"  - RCTS003: {'存在 ✓' if 'RCTS003' in params else '不存在 ✗'}")
        print(f"  - TORCS001: {params['TORCS001'][:50]}...")
        print(f"  - TORCS002: {params['TORCS002']}")
        
        # 发送 HTTP 请求
        print(f"\n正在发送请求到：{spider.base_url}/CommonRequestServlet")
        
        # 注意：RCTS004 应该作为 POST body 参数，不是 header
        response = requests.post(
            f"{spider.base_url}/CommonRequestServlet",
            headers={k: v for k, v in params.items() if k != 'RCTS004'},  # RCTS004 不放在 header
            data={'RCTS004': sql},  # RCTS004 放在 body
            timeout=30
        )
        
        print(f"响应状态码：{response.status_code}")
        
        # 解析响应
        if response.status_code == 200:
            result = spider.parse_response(response.text)
            
            if result['success']:
                print(f"\n✅ 查询成功！")
                print(f"  - 返回行数：{result['row_count']}")
                print(f"  - 列数：{len(result['columns'])}")
                
                # 显示列名
                if result['columns']:
                    print(f"  - 列名：{', '.join(result['columns'][:5])}...")
                
                # 显示前 3 行数据
                if result['data'] and len(result['data']) > 0:
                    print(f"\n前 3 行数据预览:")
                    for i, row in enumerate(result['data'][:3], 1):
                        print(f"  {i}. {row}")
                
                return True, result
            else:
                print(f"\n❌ 查询失败：{result['message']}")
                return False, None
        else:
            print(f"\n❌ HTTP 错误：{response.status_code}")
            print(f"响应内容：{response.text[:200]}")
            return False, None
            
    except Exception as e:
        print(f"\n❌ 发生异常：{str(e)}")
        import traceback
        traceback.print_exc()
        return False, None


def test_export_report():
    """测试导出报表功能"""
    print("\n" + "=" * 60)
    print("测试 2: 导出报表功能")
    print("=" * 60)
    
    spider = FluxWMSSpiderV3(
        user_id='020029',
        password='123456'
    )
    
    # 报表查询 SQL（示例：库存报表）- 使用单行格式避免 header 验证错误
    report_sql = "SELECT w.wh_name, p.sku_code, p.sku_name, SUM(i.qty) as total_qty FROM t_inventory i LEFT JOIN t_warehouse w ON i.wh_id = w.wh_id LEFT JOIN t_product p ON i.product_id = p.product_id GROUP BY w.wh_name, p.sku_code, p.sku_name ORDER BY w.wh_name, p.sku_code"
    
    request_data = {
        'servlet': 'ReportServlet',
        'method': 'exportReport',
        'function': '库存报表导出',
        'is_page_query': False,
        'is_to_utf8': True,
    }
    
    try:
        params = spider.generate_request_params(
            rcts004=report_sql,
            request_data=request_data
        )
        
        print(f"\n✓ 已生成报表导出参数")
        print(f"  - Servlet: ReportServlet")
        print(f"  - Method: exportReport")
        
        print(f"\n正在发送报表导出请求...")
        
        # RCTS004 放在 body，其他参数放在 header
        response = requests.post(
            f"{spider.base_url}/ReportServlet",
            headers={k: v for k, v in params.items() if k != 'RCTS004'},
            data={'RCTS004': report_sql},
            timeout=60
        )
        
        print(f"响应状态码：{response.status_code}")
        
        if response.status_code == 200:
            # 检查是否是文件下载
            content_disposition = response.headers.get('Content-Disposition', '')
            
            if 'attachment' in content_disposition:
                # 提取文件名
                filename = content_disposition.split('filename=')[-1].strip('"\'')
                print(f"\n✅ 报表导出成功！")
                print(f"  - 文件名：{filename}")
                print(f"  - 文件大小：{len(response.content)} bytes")
                
                # 保存文件
                output_filename = f"report_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
                with open(output_filename, 'wb') as f:
                    f.write(response.content)
                
                print(f"  - 已保存到：{output_filename}")
                return True, output_filename
            else:
                # 尝试解析为文本
                result = spider.parse_response(response.text)
                if result['success']:
                    print(f"\n✅ 报表查询成功！")
                    print(f"  - 返回行数：{result['row_count']}")
                    
                    # 保存为 CSV
                    if result['data']:
                        output_filename = f"report_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
                        with open(output_filename, 'w', encoding='utf-8', newline='') as f:
                            # 写入列名
                            if result['columns']:
                                f.write(','.join(result['columns']) + '\n')
                            
                            # 写入数据
                            for row in result['data']:
                                # 处理逗号
                                row_str = ','.join([str(cell).replace(',', ';') for cell in row])
                                f.write(row_str + '\n')
                        
                        print(f"  - 已保存到：{output_filename}")
                        return True, output_filename
                else:
                    print(f"\n❌ 报表查询失败：{result['message']}")
                    return False, None
        else:
            print(f"\n❌ HTTP 错误：{response.status_code}")
            return False, None
            
    except Exception as e:
        print(f"\n❌ 发生异常：{str(e)}")
        import traceback
        traceback.print_exc()
        return False, None


def test_login():
    """测试登录功能"""
    print("=" * 60)
    print("测试 3: 登录功能测试")
    print("=" * 60)
    
    spider = FluxWMSSpiderV3(
        user_id='020029',
        password='123456'
    )
    
    login_data = {
        'servlet': 'LoginServlet',
        'method': 'doLogin',
        'function': '用户登录',
        'user_id': '020029',
    }
    
    try:
        params = spider.generate_request_params(request_data=login_data)
        
        print(f"\n✓ 已生成登录参数")
        print(f"  - RCTS003 (密码哈希): {'存在 ✓' if 'RCTS003' in params else '不存在 ✗'}")
        
        print(f"\n正在发送登录请求...")
        
        response = requests.post(
            f"{spider.base_url}/LoginServlet",
            headers=params,
            timeout=30
        )
        
        print(f"响应状态码：{response.status_code}")
        
        if response.status_code == 200:
            result = spider.parse_response(response.text)
            if result['success']:
                print(f"\n✅ 登录成功！")
                print(f"  - 用户信息：{result.get('user_info', 'N/A')}")
                return True
            else:
                print(f"\n❌ 登录失败：{result['message']}")
                return False
        else:
            print(f"\n❌ HTTP 错误：{response.status_code}")
            return False
            
    except Exception as e:
        print(f"\n❌ 发生异常：{str(e)}")
        return False


def main():
    """主测试函数"""
    print("\n" + "=" * 60)
    print("fluxWMS 爬虫 v3.1 - 真实环境测试")
    print("开始时间:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("=" * 60)
    
    results = []
    
    # 测试 1: 登录功能
    login_success = test_login()
    results.append(('登录测试', login_success))
    
    # 测试 2: 基本查询
    query_success, query_result = test_basic_query()
    results.append(('基本查询', query_success))
    
    # 测试 3: 导出报表
    export_success, export_file = test_export_report()
    results.append(('导出报表', export_success))
    
    # 汇总结果
    print("\n" + "=" * 60)
    print("测试结果汇总")
    print("=" * 60)
    
    for test_name, success in results:
        status = "✅ 通过" if success else "❌ 失败"
        print(f"{test_name}: {status}")
    
    total_passed = sum(1 for _, s in results if s)
    total_tests = len(results)
    
    print(f"\n总计：{total_passed}/{total_tests} 个测试通过")
    
    if total_passed == total_tests:
        print("\n🎉 所有测试通过！系统运行正常！")
    else:
        print(f"\n⚠️  有 {total_tests - total_passed} 个测试失败，请检查配置和网络连接")
    
    print("=" * 60)


if __name__ == '__main__':
    main()
