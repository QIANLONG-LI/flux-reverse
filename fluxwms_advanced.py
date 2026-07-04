"""
fluxWMS 高级查询脚本
支持:
  - 自定义查询条件
  - 定时自动查询
  - 增量下载
  - 数据去重
  - 多格式导出
  - 错误重试机制

使用方法:
  # 基本查询
  python fluxwms_advanced.py
  
  # 定时查询 (每 30 分钟)
  python fluxwms_advanced.py --interval 1800
  
  # 自定义输出目录
  python fluxwms_advanced.py --output-dir "D:\导出数据"
"""

import argparse
import schedule
import time
from datetime import datetime, timedelta
from pathlib import Path
import hashlib


class FluxWMSAdvancedClient:
    """fluxWMS 高级客户端"""
    
    def __init__(self, config_file='config.json', output_dir='output'):
        """
        初始化
        
        Args:
            config_file: 配置文件路径
            output_dir: 输出目录
        """
        from fluxwms_api_client import FluxWMSAPIClient, FluxWMSResponseParser
        
        self.client = FluxWMSAPIClient(config_file)
        self.parser = FluxWMSResponseParser
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # 历史记录 (用于增量下载)
        self.history_file = self.output_dir / 'download_history.json'
        self.history = self._load_history()
        
        print(f"[OK] 初始化完成")
        print(f"    输出目录：{self.output_dir.absolute()}")
        print(f"    用户 ID: {self.client.user_id}")
    
    def _load_history(self) -> dict:
        """加载下载历史"""
        if self.history_file.exists():
            import json
            with open(self.history_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {'downloaded_ids': [], 'last_update': None}
    
    def _save_history(self):
        """保存下载历史"""
        import json
        # 只保留最近 10000 条记录
        self.history['downloaded_ids'] = self.history['downloaded_ids'][-10000:]
        with open(self.history_file, 'w', encoding='utf-8') as f:
            json.dump(self.history, f, ensure_ascii=False, indent=2)
    
    def query_and_save(self, 
                       rcts004: str = None,
                       save_csv: bool = True,
                       save_json: bool = False,
                       show_preview: bool = True,
                       deduplicate: bool = True) -> dict:
        """
        查询并保存数据
        
        Args:
            rcts004: RCTS004 参数
            save_csv: 是否保存 CSV
            save_json: 是否保存 JSON
            show_preview: 是否显示预览
            deduplicate: 是否去重
            
        Returns:
            查询结果
        """
        # 执行查询
        result = self.client.query(rcts004)
        
        if not result or not result.get('success'):
            print("[FAIL] 查询失败")
            return result
        
        data = result.get('data', [])
        print(f"[✓] 查询成功：{len(data)} 条记录")
        
        # 去重处理
        if deduplicate and data:
            key_field = result['columns'][0] if result.get('columns') else list(data[0].keys())[0]
            original_count = len(data)
            
            unique_data = []
            seen_ids = set(self.history['downloaded_ids'])
            
            for row in data:
                row_id = row.get(key_field, '')
                if row_id not in seen_ids:
                    unique_data.append(row)
                    seen_ids.add(row_id)
                    self.history['downloaded_ids'].append(row_id)
            
            new_count = len(unique_data)
            duplicate_count = original_count - new_count
            
            if duplicate_count > 0:
                print(f"    去重：{duplicate_count} 条重复记录")
                print(f"    新增：{new_count} 条记录")
            
            result['data'] = unique_data
            self.history['last_update'] = datetime.now().isoformat()
            self._save_history()
        
        # 生成文件名
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # 保存 CSV
        if save_csv and data:
            filename = self.output_dir / f'fluxwms_{timestamp}.csv'
            self.client.save_to_csv(result, str(filename))
            print(f"[OK] CSV: {filename.name}")
        
        # 保存 JSON
        if save_json and data:
            filename = self.output_dir / f'fluxwms_{timestamp}.json'
            self.client.save_to_json(result, str(filename), pretty=True)
            print(f"[OK] JSON: {filename.name}")
        
        # 显示预览
        if show_preview and data:
            print("\n数据预览 (前 5 条):")
            print("-" * 80)
            for i, row in enumerate(data[:5], 1):
                print(f"{i}. {row}")
            print("-" * 80)
        
        return result
    
    def scheduled_query(self, 
                        interval: int = 1800,
                        rcts004: str = None,
                        max_runs: int = None):
        """
        定时查询
        
        Args:
            interval: 间隔时间 (秒)，默认 1800 秒 (30 分钟)
            rcts004: RCTS004 参数
            max_runs: 最大运行次数 (None 表示无限)
        """
        print(f"\n[✓] 开始定时查询")
        print(f"    间隔：{interval} 秒 ({interval/60:.1f} 分钟)")
        print(f"    输出目录：{self.output_dir.absolute()}")
        print(f"    按 Ctrl+C 停止\n")
        
        run_count = 0
        
        def job():
            nonlocal run_count
            run_count += 1
            
            print(f"\n{'='*80}")
            print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 第 {run_count} 次查询")
            print(f"{'='*80}")
            
            try:
                self.query_and_save(rcts004=rcts004)
            except Exception as e:
                print(f"[✗] 查询异常：{e}")
            
            if max_runs and run_count >= max_runs:
                print(f"\n[OK] 达到最大运行次数 {max_runs}, 停止")
                schedule.clear()
        
        # 立即执行一次
        job()
        
        # 添加定时任务
        schedule.every(interval).seconds.do(job)
        
        # 运行定时器
        while True:
            try:
                schedule.run_pending()
                time.sleep(1)
            except KeyboardInterrupt:
                print("\n\n[OK] 用户中断，停止定时查询")
                break


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='fluxWMS 高级查询工具')
    parser.add_argument('--interval', type=int, default=0, 
                        help='定时查询间隔 (秒),0 表示只执行一次')
    parser.add_argument('--output-dir', type=str, default='output',
                        help='输出目录')
    parser.add_argument('--config', type=str, default='config.json',
                        help='配置文件路径')
    parser.add_argument('--no-csv', action='store_true',
                        help='不保存 CSV')
    parser.add_argument('--json', action='store_true',
                        help='同时保存 JSON')
    parser.add_argument('--no-preview', action='store_true',
                        help='不显示数据预览')
    parser.add_argument('--no-dedup', action='store_true',
                        help='不去重')
    parser.add_argument('--max-runs', type=int, default=None,
                        help='定时查询最大运行次数')
    
    args = parser.parse_args()
    
    print("=" * 80)
    print("fluxWMS 高级查询工具")
    print("=" * 80)
    print()
    
    # 创建客户端
    client = FluxWMSAdvancedClient(
        config_file=args.config,
        output_dir=args.output_dir
    )
    
    # 从配置文件获取 RCTS004
    rcts004 = client.client.config.get('fixed_params', {}).get('RCTS004')
    
    if args.interval > 0:
        # 定时查询模式
        client.scheduled_query(
            interval=args.interval,
            rcts004=rcts004,
            max_runs=args.max_runs
        )
    else:
        # 单次查询模式
        client.query_and_save(
            rcts004=rcts004,
            save_csv=not args.no_csv,
            save_json=args.json,
            show_preview=not args.no_preview,
            deduplicate=not args.no_dedup
        )
    
    print("\n" + "=" * 80)
    print("提示:")
    print("  - 查看日志：fluxwms_api.log")
    print("  - 更新参数：编辑 config.json")
    print("  - 定时查询：--interval <秒数>")
    print("=" * 80)


if __name__ == '__main__':
    main()
