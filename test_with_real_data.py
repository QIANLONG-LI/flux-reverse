# -*- coding: utf-8 -*-
"""
使用真实抓包的 RCTS004 进行测试
"""

from fluxwms_spider_v3 import FluxWMSSpiderV3
import requests


def test_with_real_rcts004():
    """使用真实抓包的 RCTS004 测试"""
    print("=" * 60)
    print("使用真实抓包的 RCTS004 进行测试")
    print("=" * 60)
    
    spider = FluxWMSSpiderV3(user_id='020029')
    
    # 从抓包中提取的真实 RCTS004（已 URL 解码）
    real_rcts004 = "-57,-108,-94,-101,-94,-92,-109,-57,-59,39,104,127,38,108,84,40,82,82,-59,-57,-122,-140,-57,-92,-104,-101,-110,-102,-103,-103,-90,-102,-94,-74,-69,-59,39,104,127,38,108,84,40,82,82,-59,-57,-122,-140,-57,-93,-95,-73,-74,-69,-59,39,104,127,38,108,84,38,117,86,35,117,88,-59,-57,-122,-140,-57,-92,-104,-101,-110,-102,-103,-103,-90,-102,-94,-75,-69,-59,39,104,127,38,108,84,38,117,86,35,117,88,-59,-57,-122,-140,-57,-93,-95,-73,-75,-69,-59,39,104,127,38,108,84,40,81,86,38,119,92,-59,-57,-122,-140,-57,-92,-104,-101,-110,-102,-103,-103,-90,-102,-94,-76,-69,-59,39,104,127,38,108,84,40,81,86,38,119,92,-59,-57,-122,-140,-57,-93,-95,-73,-76,-69,-59,36,105,135,37,94,91,38,119,92,-59,-57,-122,-140,-57,-92,-104,-101,-110,-102,-103,-103,-90,-102,-94,-77,-69,-59,36,105,135,37,94,91,38,119,92,-59,-57,-122,-140,-57,-93,-95,-73,-77,-69,-59,39,121,139,37,131,128,-59,-57,-122,-140,-57,-92,-104,-101,-110,-102,-103,-103,-90,-102,-94,-78,-69,-59,39,121,139,37,131,128,-59,-57,-122,-140,-57,-93,-95,-73,-78,-69,-59,40,81,121,39,82,121,-59,-57,-122,-140,-57,-92,-104,-101,-110,-102,-103,-103,-90,-102,-94,-79,-69,-59,40,81,121,39,82,121,-59,-57,-122,-140,-57,-93,-95,-73,-79,-57,-95,-107,-104,-102,-57,-111,-120,39,104,127,38,108,84,37,81,99,38,119,132,-74,-57,-144,-129,-126,-139,-126,-57,-74,-86,-74,-57,-90,-103,-93,-57,-59,39,104,127,38,108,84,38,117,86,35,117,88,-59,-57,-87,-86,-57,-57,-64,-75,-73,-75,-79,-70,-73,-77,-70,-73,-76,-64,-57,-57,-57,-57,-61,-60,-74,-61,-60,-74,-73,-73,-61,-60,-92,-104,-101,-110,-102,-103,-103,-90,-102,-94,-74,-61,-60,-92,-104,-101,-110,-102,-103,-103,-90,-102,-94,-74,-61,-60,6799"
    
    # 生成其他参数
    params = spider.generate_request_params(rcts004=real_rcts004)
    
    print(f"\n✓ 已生成请求参数")
    print(f"  - RCTS001: {params['RCTS001']}")
    print(f"  - RCTS005: {params['RCTS005']}")
    print(f"  - RCTS017: {params['RCTS017']}")
    print(f"  - TORCS002: {params['TORCS002']}")
    
    # 构建请求
    url = f"{spider.base_url}{spider.servlet_path}"
    headers = {k: v for k, v in params.items() if k != 'RCTS004'}
    body = {'RCTS004': real_rcts004}
    query_params = {'reqvar': 'sqlQueryV1'}
    
    print(f"\n正在发送请求到：{url}")
    
    try:
        response = requests.post(
            url,
            headers=headers,
            params=query_params,
            data=body,
            timeout=30
        )
        
        print(f"\n响应状态码：{response.status_code}")
        
        if response.status_code == 200:
            print(f"\n✅ 请求成功！")
            
            # 解析响应
            result = spider.parse_response(response.text)
            
            if result['success']:
                print(f"\n🎉 查询成功！")
                print(f"  - 返回行数：{result.get('row_count', 'N/A')}")
                
                # 显示列名
                if result.get('columns'):
                    print(f"  - 列名：{', '.join(result['columns'][:10])}...")
                
                # 显示前几行数据
                if result.get('data') and len(result['data']) > 0:
                    print(f"\n前 3 行数据预览:")
                    for i, row in enumerate(result['data'][:3], 1):
                        print(f"  {i}. {row}")
                
                return True, result
            else:
                print(f"\n❌ 业务逻辑失败：{result.get('message', 'Unknown error')}")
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


if __name__ == '__main__':
    success, result = test_with_real_rcts004()
    
    print("\n" + "=" * 60)
    if success:
        print("✅ 测试通过！使用真实 RCTS004 可以成功查询！")
    else:
        print("❌ 测试失败，请检查原因")
    print("=" * 60)
