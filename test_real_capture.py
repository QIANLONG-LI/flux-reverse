# -*- coding: utf-8 -*-
"""
fluxWMS 爬虫 v3.1 - 基于真实抓包的测试
使用真实的服务器地址和 Servlet 路径
"""

from fluxwms_spider_v3 import FluxWMSSpiderV3
import json
from datetime import datetime


def test_real_query():
    """使用真实配置测试查询"""
    print("=" * 60)
    print("fluxWMS 爬虫 v3.1 - 真实环境测试")
    print("=" * 60)
    print(f"开始时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # 创建爬虫实例（使用真实配置）
    spider = FluxWMSSpiderV3(
        user_id='020029',
        password=None  # 从抓包看，这个请求没有 RCTS003，可能是免密登录或已缓存
    )
    
    print("配置信息:")
    print(f"  服务器地址：{spider.base_url}")
    print(f"  Servlet 路径：{spider.servlet_path}")
    print(f"  用户 ID: {spider.user_id}")
    print()
    
    # 测试 SQL（从抓包数据推断的查询）
    # 根据返回数据，查询的应该是库存相关信息
    test_sql = "SELECT TOP 10 * FROM t_inventory"
    
    print(f"执行查询：{test_sql}")
    print()
    
    # 执行查询
    result = spider.execute_query(test_sql)
    
    # 显示结果
    if result['success']:
        print("✅ 查询成功！")
        print(f"  返回行数：{result.get('row_count', 'N/A')}")
        
        # 显示列名
        if result.get('columns'):
            print(f"  列名：{', '.join(result['columns'][:10])}...")
        
        # 显示前几行数据
        if result.get('data') and len(result['data']) > 0:
            print(f"\n前 3 行数据预览:")
            for i, row in enumerate(result['data'][:3], 1):
                print(f"  {i}. {row}")
        
        return True, result
    else:
        print("❌ 查询失败！")
        print(f"  错误信息：{result.get('message', 'Unknown error')}")
        return False, None


def test_with_rcts003():
    """测试带密码哈希的查询（需要真实密码）"""
    print("\n" + "=" * 60)
    print("测试带认证的查询（需要提供密码）")
    print("=" * 60)
    
    # TODO: 替换为真实密码
    password = None  # input("请输入密码：") or None
    
    if not password:
        print("⚠️  未提供密码，跳过此测试")
        return False, None
    
    spider = FluxWMSSpiderV3(
        user_id='020029',
        password=password
    )
    
    test_sql = "SELECT TOP 5 * FROM t_user"
    
    print(f"执行查询：{test_sql}")
    
    result = spider.execute_query(test_sql)
    
    if result['success']:
        print("✅ 认证查询成功！")
        return True, result
    else:
        print("❌ 认证查询失败！")
        print(f"  错误信息：{result.get('message', 'Unknown error')}")
        return False, None


def compare_with_captured_data():
    """对比生成的参数与抓包数据"""
    print("\n" + "=" * 60)
    print("参数对比验证")
    print("=" * 60)
    
    spider = FluxWMSSpiderV3(user_id='020029')
    
    # 生成参数
    params = spider.generate_request_params(rcts004="TEST_SQL")
    
    print("\n生成的关键参数:")
    print(f"  RCTS001: {params['RCTS001']}")
    print(f"  RCTS005: {params['RCTS005']}")
    print(f"  RCTS017: {params['RCTS017']}")
    
    print("\n抓包中的参数（参考）:")
    print(f"  RCTS001: -77,-76,-74,152")
    print(f"  RCTS005: -103,78")
    print(f"  RCTS017: -114,89")
    
    # 验证是否一致
    match_001 = params['RCTS001'] == '-77,-76,-74,152'
    match_017 = params['RCTS017'] == '-114,89'
    
    print(f"\n验证结果:")
    print(f"  RCTS001: {'✅ 匹配' if match_001 else '❌ 不匹配'}")
    print(f"  RCTS017: {'✅ 匹配' if match_017 else '❌ 不匹配'}")
    
    return match_001 and match_017


def main():
    """主测试函数"""
    results = []
    
    # 测试 1: 参数对比验证
    param_match = compare_with_captured_data()
    results.append(('参数验证', param_match))
    
    # 测试 2: 真实查询
    query_success, query_result = test_real_query()
    results.append(('真实查询', query_success))
    
    # 测试 3: 带认证查询（可选）
    # auth_success, _ = test_with_rcts003()
    # results.append(('认证查询', auth_success))
    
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
        print("\n🎉 所有测试通过！系统可以正常运行！")
    else:
        print(f"\n⚠️  有 {total_tests - total_passed} 个测试失败")
        if not param_match:
            print("   → 请检查 RCTS 编码器实现")
        if not query_success:
            print("   → 请检查网络连接和服务器配置")
    
    print("=" * 60)


if __name__ == '__main__':
    main()
