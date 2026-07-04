"""
RCTS004 模板管理器
用于保存、加载和管理 RCTS004 模板
"""

import json
import os
from datetime import datetime


class RCTSTemplateManager:
    """RCTS004 模板管理器"""
    
    def __init__(self, config_file="rcts_templates.json"):
        """
        初始化模板管理器
        
        Args:
            config_file: 配置文件路径
        """
        self.config_file = config_file
        self.templates = self.load_templates()
    
    def load_templates(self):
        """加载模板库"""
        if not os.path.exists(self.config_file):
            return {}
        
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                templates = json.load(f)
                print(f"[OK] 已加载 {len(templates)} 个模板")
                return templates
        except Exception as e:
            print(f"[WARN] 加载模板失败：{e}")
            return {}
    
    def save_template(self, name, rcts004, description="", metadata=None):
        """
        保存新模板
        
        Args:
            name: 模板名称（唯一标识）
            rcts004: RCTS004 字符串（URL 解码后的格式，如 "-57,-108,-94,..."）
            description: 模板描述
            metadata: 元数据（查询类型、仓库、天数等）
        """
        # 解析 RCTS004
        numbers = [int(x) for x in rcts004.split(',')]
        checksum = numbers[-1]
        days = 6800 - checksum if checksum else 0
        
        template = {
            "name": name,
            "rcts004": rcts004,
            "description": description,
            "created_at": datetime.now().isoformat(),
            "metadata": metadata or {},
            "stats": {
                "length": len(numbers),
                "checksum": checksum,
                "estimated_days": days
            }
        }
        
        self.templates[name] = template
        self._save()
        
        print(f"[OK] 已保存模板：{name}")
        print(f"     描述：{description}")
        print(f"     长度：{len(numbers)} 个数字")
        print(f"     校验和：{checksum} (约 {days} 天)")
        
        return template
    
    def get_template(self, name):
        """获取模板"""
        return self.templates.get(name)
    
    def list_templates(self):
        """列出所有模板"""
        if not self.templates:
            print("[INFO] 暂无模板")
            return []
        
        print(f"\n[模板库] 共 {len(self.templates)} 个模板:\n")
        for i, (name, template) in enumerate(self.templates.items(), 1):
            stats = template.get('stats', {})
            desc = template.get('description', '')
            print(f"{i}. {name}")
            print(f"   描述：{desc}")
            print(f"   长度：{stats.get('length', '?')} | 校验和：{stats.get('checksum', '?')} | 估算天数：{stats.get('estimated_days', '?')}")
            print(f"   创建时间：{template.get('created_at', 'Unknown')}")
            print()
        
        return list(self.templates.keys())
    
    def delete_template(self, name):
        """删除模板"""
        if name in self.templates:
            del self.templates[name]
            self._save()
            print(f"[OK] 已删除模板：{name}")
            return True
        else:
            print(f"[ERROR] 模板不存在：{name}")
            return False
    
    def update_checksum(self, rcts004, new_checksum):
        """
        更新 RCTS004 的校验和
        
        Args:
            rcts004: RCTS004 字符串
            new_checksum: 新的校验和
            
        Returns:
            修改后的 RCTS004
        """
        values = rcts004.split(',')
        values[-1] = str(new_checksum)
        return ','.join(values)
    
    def generate_by_days(self, template_name, days):
        """
        根据天数生成 RCTS004
        
        Args:
            template_name: 模板名称
            days: 天数
            
        Returns:
            生成的 RCTS004，如果失败返回 None
        """
        template = self.get_template(template_name)
        if not template:
            print(f"[ERROR] 模板不存在：{template_name}")
            return None
        
        # 计算新的校验和
        new_checksum = 6800 - days
        rcts004 = template['rcts004']
        
        # 更新校验和
        new_rcts004 = self.update_checksum(rcts004, new_checksum)
        
        print(f"[OK] 基于模板 '{template_name}' 生成 {days} 天的 RCTS004")
        print(f"     原校验和：{template['stats']['checksum']}")
        print(f"     新校验和：{new_checksum}")
        
        return new_rcts004
    
    def _save(self):
        """保存到文件"""
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(self.templates, f, indent=2, ensure_ascii=False)


def main():
    """交互式命令行界面"""
    mgr = RCTSTemplateManager()
    
    print("=" * 80)
    print("RCTS004 模板管理器")
    print("=" * 80)
    print()
    
    while True:
        print("\n请选择操作:")
        print("1. 列出所有模板")
        print("2. 添加新模板")
        print("3. 根据模板生成 RCTS004")
        print("4. 删除模板")
        print("5. 退出")
        print()
        
        choice = input("输入选项 (1-5): ").strip()
        
        if choice == '1':
            mgr.list_templates()
            
        elif choice == '2':
            name = input("模板名称: ").strip()
            if not name:
                print("[ERROR] 名称不能为空")
                continue
                
            rcts004 = input("RCTS004 (逗号分隔的数字): ").strip()
            if not rcts004:
                print("[ERROR] RCTS004 不能为空")
                continue
                
            description = input("描述: ").strip()
            
            # 尝试提取元数据
            metadata = {}
            query_type = input("查询类型 (如 inventory/order): ").strip()
            if query_type:
                metadata['query_type'] = query_type
                
            warehouse = input("仓库代码: ").strip()
            if warehouse:
                metadata['warehouse'] = warehouse
            
            mgr.save_template(name, rcts004, description, metadata)
            
        elif choice == '3':
            template_name = input("模板名称: ").strip()
            days_str = input("天数: ").strip()
            
            try:
                days = int(days_str)
                result = mgr.generate_by_days(template_name, days)
                
                if result:
                    print(f"\n[OK] 生成的 RCTS004:")
                    print(result[:200] + "..." if len(result) > 200 else result)
                    
                    # 询问是否复制
                    copy = input("\n是否复制到剪贴板？(y/n): ").strip().lower()
                    if copy == 'y':
                        try:
                            import pyperclip
                            pyperclip.copy(result)
                            print("[OK] 已复制到剪贴板")
                        except:
                            print("[WARN] 无法访问剪贴板，请手动复制")
                            
            except ValueError:
                print("[ERROR] 天数必须是整数")
            
        elif choice == '4':
            name = input("要删除的模板名称: ").strip()
            mgr.delete_template(name)
            
        elif choice == '5':
            print("\n[OK] 再见！")
            break
            
        else:
            print("[ERROR] 无效选项")


if __name__ == "__main__":
    main()
