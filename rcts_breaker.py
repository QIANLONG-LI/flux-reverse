"""
RCTS 参数动态生成器 - 破解版
目标：不依赖抓包，动态生成 RCTS 参数
"""

import base64
import json
from typing import Dict, List, Optional


class RCTSBreaker:
    """RCTS 参数破解器"""
    
    def __init__(self):
        # 已知的固定模式（从抓包数据分析）
        self.known_patterns = {
            'header': [-59, -57],  # 常见的开头
            'separator': [-57, -59],  # 分隔符模式
            'footer': [-61, -60],  # 可能的结尾
        }
        
        # 字符映射表（待完善）
        self.char_map = self._build_initial_char_map()
    
    def _build_initial_char_map(self) -> Dict[int, int]:
        """
        建立初始字符映射表
        基于常见字符的猜测
        """
        char_map = {}
        
        # 数字 0-9 的 ASCII 码是 48-57
        for i in range(48, 58):
            # 假设简单的 XOR 加密
            char_map[i] = i - 128  # 示例变换
        
        # 横杠 - 的 ASCII 码是 45
        char_map[45] = 45 - 128
        
        # 冒号 : 的 ASCII 码是 58
        char_map[58] = 58 - 128
        
        return char_map
    
    def encode_query_condition(self, condition_type: str, value: str) -> List[int]:
        """
        编码单个查询条件
        
        Args:
            condition_type: 条件类型 (date, warehouse, type 等)
            value: 条件值
            
        Returns:
            编码后的字节列表
        """
        # TODO: 需要更多样本数据来完善这个函数
        
        # 临时方案：使用占位符
        if condition_type == 'date_range':
            # 日期范围格式：YYYY-MM-DD ~ YYYY-MM-DD
            return self._encode_date_range(value)
        elif condition_type == 'warehouse':
            # 仓库代码
            return self._encode_warehouse(value)
        else:
            # 未知类型，返回空
            return []
    
    def _encode_date_range(self, date_str: str) -> List[int]:
        """
        编码日期范围
        
        示例输入："2026-04-01~2026-04-03"
        """
        # 将字符串转为 ASCII 码
        ascii_codes = [ord(c) for c in date_str]
        
        # 应用映射表转换
        encoded = []
        for code in ascii_codes:
            if code in self.char_map:
                encoded.append(self.char_map[code])
            else:
                # 未知字符，使用默认变换
                encoded.append(code - 128)
        
        return encoded
    
    def _encode_warehouse(self, warehouse_code: str) -> List[int]:
        """
        编码仓库代码
        
        示例输入："KJWMS"
        """
        ascii_codes = [ord(c) for c in warehouse_code]
        encoded = [code - 128 for code in ascii_codes]
        return encoded
    
    def generate_rcts004(self, conditions: List[Dict]) -> str:
        """
        生成完整的 RCTS004 参数
        
        Args:
            conditions: 查询条件列表
                [
                    {'type': 'date_range', 'value': '2026-04-01~2026-04-03'},
                    {'type': 'warehouse', 'value': 'KJWMS'},
                    ...
                ]
                
        Returns:
            URL 编码的 RCTS004 字符串
        """
        all_bytes = []
        
        # 添加头部
        all_bytes.extend(self.known_patterns['header'])
        
        # 编码每个条件
        for cond in conditions:
            encoded = self.encode_query_condition(cond['type'], cond['value'])
            all_bytes.extend(encoded)
            # 添加分隔符
            all_bytes.extend(self.known_patterns['separator'])
        
        # 移除最后一个多余的分隔符
        if len(all_bytes) > len(self.known_patterns['separator']):
            all_bytes = all_bytes[:-len(self.known_patterns['separator'])]
        
        # 转为逗号分隔的字符串
        rcts004 = ','.join(str(b) for b in all_bytes)
        
        # URL 编码
        from urllib.parse import quote
        rcts004_encoded = quote(rcts004)
        
        return rcts004_encoded
    
    def analyze_sample(self, rcts004: str, conditions: Dict) -> Dict:
        """
        分析样本数据，帮助破解算法
        
        Args:
            rcts004: 抓包获取的 RCTS004 值
            conditions: 对应的查询条件
            
        Returns:
            分析结果
        """
        # URL 解码
        from urllib.parse import unquote
        decoded = unquote(rcts004)
        
        # 分割为数字列表
        numbers = [int(x) for x in decoded.split(',')]
        
        analysis = {
            'total_length': len(numbers),
            'unique_values': len(set(numbers)),
            'min_value': min(numbers),
            'max_value': max(numbers),
            'patterns': [],
            'possible_encoding': 'unknown'
        }
        
        # 查找重复模式
        for i in range(len(numbers) - 3):
            pattern = tuple(numbers[i:i+4])
            if numbers.count(pattern[0]) > 3:  # 如果某个值重复出现
                analysis['patterns'].append({
                    'position': i,
                    'pattern': list(pattern)
                })
        
        # 推测编码方式
        if analysis['min_value'] < -100 and analysis['max_value'] > 100:
            analysis['possible_encoding'] = 'XOR or substitution cipher'
        elif all(-128 <= n <= 127 for n in numbers):
            analysis['possible_encoding'] = 'signed byte representation'
        
        return analysis


class DynamicFluxWMSClient:
    """动态 fluxWMS 客户端（不需要手动抓包）"""
    
    def __init__(self, user_id='020029'):
        self.user_id = user_id
        self.breaker = RCTSBreaker()
        
    def build_query(self, 
                    start_date: Optional[str] = None,
                    end_date: Optional[str] = None,
                    warehouse: Optional[str] = None,
                    doc_type: Optional[str] = None,
                    **kwargs) -> Dict:
        """
        构建查询参数（完全动态，无需抓包）
        
        Args:
            start_date: 开始日期 (YYYY-MM-DD)
            end_date: 结束日期 (YYYY-MM-DD)
            warehouse: 仓库代码
            doc_type: 单据类型
            **kwargs: 其他扩展参数
            
        Returns:
            完整的请求参数字典
        """
        import time
        from fluxwms_api_client import FluxWMSEncryption
        
        # 生成时间戳
        timestamp = str(int(time.time() * 1000))
        
        # 自动生成 TORCS 参数
        torcs001 = FluxWMSEncryption.encode_torcs001(self.user_id, timestamp)
        torcs002 = timestamp
        torcs003 = FluxWMSEncryption.generate_torcs003(timestamp, self.user_id)
        
        # 动态生成 RCTS004
        conditions = []
        
        if start_date and end_date:
            conditions.append({
                'type': 'date_range',
                'value': f'{start_date}~{end_date}'
            })
        
        if warehouse:
            conditions.append({
                'type': 'warehouse',
                'value': warehouse
            })
        
        if doc_type:
            conditions.append({
                'type': 'doc_type',
                'value': doc_type
            })
        
        # 生成 RCTS004（如果还没有破解，使用占位符）
        if conditions:
            rcts004 = self.breaker.generate_rcts004(conditions)
        else:
            # 无条件查询，使用已知的固定值
            rcts004 = "-57%2C-108%2C-94%2C-101%2C-94%2C-92%2C-109%2C-57%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C40%2C82%2C82%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-74%2C-69%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C40%2C82%2C82%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-74%2C-69%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C38%2C117%2C86%2C35%2C117%2C88%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-75%2C-69%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C38%2C117%2C86%2C35%2C117%2C88%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-75%2C-69%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C40%2C81%2C86%2C38%2C119%2C92%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-76%2C-69%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C40%2C81%2C86%2C38%2C119%2C92%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-76%2C-69%2C-59%2C36%2C105%2C135%2C37%2C94%2C91%2C38%2C119%2C92%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-77%2C-69%2C-59%2C36%2C105%2C135%2C37%2C94%2C91%2C38%2C119%2C92%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-77%2C-69%2C-59%2C39%2C121%2C139%2C37%2C131%2C128%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-78%2C-69%2C-59%2C39%2C121%2C139%2C37%2C131%2C128%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-78%2C-69%2C-59%2C40%2C81%2C121%2C39%2C82%2C121%2C-59%2C-57%2C-122%2C-140%2C-57%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-79%2C-69%2C-59%2C40%2C81%2C121%2C39%2C82%2C121%2C-59%2C-57%2C-122%2C-140%2C-57%2C-93%2C-95%2C-73%2C-79%2C-57%2C-95%2C-107%2C-104%2C-102%2C-57%2C-111%2C-120%2C39%2C104%2C127%2C38%2C108%2C84%2C37%2C81%2C99%2C38%2C119%2C132%2C-74%2C-57%2C-144%2C-129%2C-126%2C-139%2C-126%2C-57%2C-74%2C-86%2C-74%2C-57%2C-90%2C-103%2C-93%2C-57%2C-59%2C39%2C104%2C127%2C38%2C108%2C84%2C38%2C117%2C86%2C35%2C117%2C88%2C-59%2C-57%2C-87%2C-86%2C-57%2C-57%2C-64%2C-75%2C-73%2C-75%2C-79%2C-70%2C-73%2C-77%2C-70%2C-73%2C-75%2C-64%2C-57%2C-57%2C-57%2C-57%2C-61%2C-60%2C-74%2C-61%2C-60%2C-74%2C-73%2C-73%2C-61%2C-60%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-74%2C-61%2C-60%2C-92%2C-104%2C-101%2C-110%2C-102%2C-103%2C-103%2C-90%2C-102%2C-94%2C-74%2C-61%2C-60%2C6798"
        
        # 固定的 RCTS 参数（这些通常不变）
        fixed_params = {
            'RCTS001': '-77,-76,-74,152',
            'RCTS005': '-103,78',
            'RCTS006': '-75,-73,-75,-79,-73,-77,-73,-76,-75,-74,-77,-82,-73,-73,-73,-73,-73,-77,-78,-74,-122,-141,-74,-82,-75,-74,-79,-81,-73,-73,-74,-73,-73,-77,1824',
            'RCTS007': '-74,-82,-75,-71,-74,-79,-81,-71,-74,-71,-77,554',
            'RCTS008': '-140,-138,-133,-138,-142,-126,-139,-146,902',
            'RCTS009': '-140,-138,-133,-106,-142,-126,-139,-146,-111,-74,1005',
            'RCTS010': '-126,-145,-124,-142,-141,-126,-106,-142,-126,-139,-146,-91,-146,-108,-138,-133,1679',
            'RCTS011': '-73,-75,-73,-73,-75,-82,301',
            'RCTS012': '-92,-103,145',
            'RCTS013': '-112,-102,-108,247',
            'RCTS016': '-111,-75,136',
            'RCTS017': '-114,89',
            'RCTS018': '-103,78',
            'RCTS019': '-103,78',
            'RCTS020': '-96,-91,-100,212'
        }
        
        # 组装所有参数
        params = {
            'TORCS001': torcs001,
            'TORCS002': torcs002,
            'TORCS003': torcs003,
            'RCTS004': rcts004,
            **fixed_params
        }
        
        return params


def test_dynamic_generation():
    """测试动态生成 RCTS 参数"""
    print("=" * 80)
    print("测试 RCTS 动态参数生成")
    print("=" * 80)
    
    client = DynamicFluxWMSClient()
    
    # 测试 1: 无条件查询
    print("\n[测试 1] 无条件查询")
    params1 = client.build_query()
    print(f"RCTS004 长度：{len(params1['RCTS004'])}")
    
    # 测试 2: 日期范围查询
    print("\n[测试 2] 日期范围查询")
    params2 = client.build_query(
        start_date='2026-04-01',
        end_date='2026-04-03'
    )
    print(f"RCTS004 长度：{len(params2['RCTS004'])}")
    
    # 测试 3: 仓库查询
    print("\n[测试 3] 仓库查询")
    params3 = client.build_query(warehouse='KJWMS')
    print(f"RCTS004 长度：{len(params3['RCTS004'])}")
    
    # 测试 4: 组合查询
    print("\n[测试 4] 组合查询")
    params4 = client.build_query(
        start_date='2026-04-01',
        end_date='2026-04-03',
        warehouse='KJWMS'
    )
    print(f"RCTS004 长度：{len(params4['RCTS004'])}")
    
    print("\n" + "=" * 80)
    print("⚠️  注意：当前使用的是占位符算法")
    print("需要提供真实抓包数据来完善加密逻辑")
    print("=" * 80)


if __name__ == '__main__':
    test_dynamic_generation()
