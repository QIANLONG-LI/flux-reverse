"""
使用模板系统查询 fluxWMS 数据

示例：使用 RCTS004 模板进行库存查询
"""

from fluxwms_api_client import FluxWMSAPIClient


def main():
    print("=" * 80)
    print("fluxWMS 模板查询示例")
    print("=" * 80)
    print()
    
    # 创建客户端（默认启用模板系统）
    client = FluxWMSAPIClient(use_template=True)
    
    # 列出所有可用模板
    print("[1] 查看模板库:")
    print("-" * 80)
    if client.template_mgr:
        client.template_mgr.list_templates()
    print()
    
    # 示例 1: 使用默认模板查询 2 天数据
    print("[2] 使用模板查询 2 天数据:")
    print("-" * 80)
    result = client.query_with_template('inventory_2days', days=2)
    
    if result and result.get('success'):
        print(f"✓ 查询成功！{result['row_count']} 条记录")
        
        # 保存为 CSV
        csv_file = client.save_to_csv(result, 'inventory_2days_result.csv')
        print(f"✓ CSV 文件：{csv_file}")
        
        # 显示前几条
        print("\n前 3 条数据预览:")
        for i, row in enumerate(result['data'][:3], 1):
            print(f"  {i}. {row}")
    else:
        print("✗ 查询失败")
    
    print()
    
    # 示例 2: 使用模板查询 3 天数据
    print("[3] 使用模板查询 3 天数据:")
    print("-" * 80)
    result = client.query_with_template('inventory_2days', days=3)
    
    if result and result.get('success'):
        print(f"✓ 查询成功！{result['row_count']} 条记录")
        
        # 保存为 JSON
        json_file = client.save_to_json(result, 'inventory_3days_result.json')
        print(f"✓ JSON 文件：{json_file}")
    else:
        print("✗ 查询失败")
    
    print()
    print("=" * 80)
    print("提示:")
    print("  1. 运行 'python rcts_template_manager.py' 管理模板")
    print("  2. 从 Wireshark 复制新的 RCTS004 可以添加更多模板")
    print("  3. 修改天数会自动更新校验和 (6800 - 天数)")
    print("=" * 80)


if __name__ == '__main__':
    main()
