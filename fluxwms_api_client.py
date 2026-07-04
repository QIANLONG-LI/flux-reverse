"""
fluxWMS API 自动查询和下载脚本
基于抓包数据分析实现

功能:
  - 自动生成加密参数 (TORCS001/002/003)
  - 使用固定的 RCTS 参数
  - 自动解析响应数据
  - 保存为 CSV/JSON 格式
  - 支持定时查询
  - 支持自定义查询条件

使用方法:
  python fluxwms_api_client.py
"""

import requests
import base64
import hashlib
import time
import csv
import json
import os
from datetime import datetime
from typing import Dict, List, Optional
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('fluxwms_api.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class FluxWMSEncryption:
    """fluxWMS 加密算法类"""
    
    @staticmethod
    def encode_torcs001(user_id: str, timestamp: str) -> str:
        """
        编码 TORCS001 (双重编码)
        
        格式：{user_id}_____{timestamp}
        编码过程:
          1. 构造字符串：user_id + "_____" + timestamp
          2. 转为 ASCII 码的十进制表示，逗号分隔
          3. 转为十六进制字符串
          4. Base64 编码
        
        Args:
            user_id: 用户 ID (如 "020029")
            timestamp: 时间戳 (毫秒)
            
        Returns:
            Base64 编码的字符串
        """
        # 步骤 1: 构造原始字符串
        original = f"{user_id}_____{timestamp}"
        
        # 步骤 2: 转为 ASCII 码的十进制表示
        ascii_codes = [str(ord(c)) for c in original]
        ascii_string = ','.join(ascii_codes)
        
        # 步骤 3: 转为十六进制
        hex_string = ascii_string.encode('utf-8').hex()
        
        # 步骤 4: Base64 编码
        encoded = base64.b64encode(hex_string.encode('utf-8')).decode('utf-8')
        
        logger.debug(f"TORCS001 编码：{original} -> {encoded}")
        return encoded
    
    @staticmethod
    def decode_torcs001(encoded_str: str) -> Dict[str, str]:
        """
        解码 TORCS001 参数
        
        Args:
            encoded_str: Base64 编码的字符串
            
        Returns:
            解码后的字典 {'user_id': ..., 'timestamp': ...}
        """
        try:
            # 步骤 1: Base64 解码
            hex_string = base64.b64decode(encoded_str).decode('utf-8')
            
            # 步骤 2: 十六进制转字符串
            ascii_string = bytes.fromhex(hex_string).decode('utf-8')
            
            # 步骤 3: 分割 ASCII 码
            ascii_codes = ascii_string.split(',')
            
            # 步骤 4: 转为字符
            original = ''.join(chr(int(code)) for code in ascii_codes if code)
            
            # 解析格式
            parts = original.split('_____')
            if len(parts) == 2:
                return {
                    'user_id': parts[0],
                    'timestamp': parts[1],
                    'original': original
                }
            else:
                return {
                    'original': original,
                    'error': 'Unknown format'
                }
                
        except Exception as e:
            logger.error(f"TORCS001 解码失败：{e}")
            return {'error': str(e)}
    
    @staticmethod
    def generate_torcs003(timestamp: str, user_id: str = "020029") -> str:
        """
        生成 TORCS003 (MD5 签名)
        
        从抓包数据分析，可能是 MD5(timestamp + user_id) 或其他组合
        这里提供几种可能的算法
        
        Args:
            timestamp: 时间戳
            user_id: 用户 ID
            
        Returns:
            MD5 签名 (32 位十六进制)
        """
        # 可能性 1: MD5(timestamp)
        sign1 = hashlib.md5(timestamp.encode()).hexdigest()
        
        # 可能性 2: MD5(timestamp + user_id)
        sign2 = hashlib.md5(f"{timestamp}{user_id}".encode()).hexdigest()
        
        # 可能性 3: MD5(user_id + timestamp)
        sign3 = hashlib.md5(f"{user_id}{timestamp}".encode()).hexdigest()
        
        # 根据抓包数据验证哪个正确
        # 暂时使用可能性 2
        logger.debug(f"TORCS003 生成：timestamp={timestamp}, user_id={user_id}")
        logger.debug(f"  选项 1: {sign1}")
        logger.debug(f"  选项 2: {sign2}")
        logger.debug(f"  选项 3: {sign3}")
        
        return sign2  # 可以修改为其他选项测试


class FluxWMSResponseParser:
    """fluxWMS 响应解析器"""
    
    @staticmethod
    def parse(response_text: str) -> Dict:
        """
        解析响应文本
        
        响应格式示例:
        YESNO$FV$Y$FF$MESSAGETEXT$FV$Get Record Successfully.$FF$ROWCOUNT$FV$100$RR$
        COLUMNNAME1$FF$DF01$FF$COLUMNNAME2$FF$DF02$RR$
        020029$FF$020029$FF$2026-04-03 10$FF$...$RR$
        
        Args:
            response_text: 响应文本
            
        Returns:
            解析后的字典
        """
        result = {
            'success': False,
            'message': '',
            'row_count': 0,
            'columns': [],
            'column_names': [],
            'data': []
        }
        
        try:
            # 检查是否成功
            if '$YESNO$FV$Y' in response_text:
                result['success'] = True
            
            # 解析消息
            msg_start = response_text.find('$MESSAGETEXT$FV$')
            if msg_start != -1:
                msg_start += len('$MESSAGETEXT$FV$')
                msg_end = response_text.find('$FF$', msg_start)
                if msg_end != -1:
                    result['message'] = response_text[msg_start:msg_end]
            
            # 解析记录数
            count_start = response_text.find('$ROWCOUNT$FV$')
            if count_start != -1:
                count_start += len('$ROWCOUNT$FV$')
                count_end = response_text.find('$FF$', count_start)
                if count_end != -1:
                    try:
                        result['row_count'] = int(response_text[count_start:count_end])
                    except:
                        pass
            
            # 分割所有部分
            parts = response_text.split('$RR$')
            
            # 查找列定义 (包含 COLUMNNAME)
            column_found = False
            data_start_index = 0
            
            for i, part in enumerate(parts):
                if not part.strip():
                    continue
                
                # 查找列名定义
                if '$COLUMNNAME' in part and not column_found:
                    fields = part.split('$FF$')
                    fields = [f.replace('$FV$', '').replace('$COLUMNNAME', '').strip() 
                             for f in fields if f.strip() and f != '$FV$']
                    
                    # 提取列名 (DF01, DF02, ...)
                    result['columns'] = [f for f in fields if f.startswith('DF') or f.startswith('O_')]
                    result['column_names'] = result['columns']
                    column_found = True
                    data_start_index = i + 1
                    break
            
            # 解析数据行
            if column_found:
                for part in parts[data_start_index:]:
                    if not part.strip() or '$YESNO$' in part:
                        continue
                    
                    fields = part.split('$FF$')
                    fields = [f.replace('$FV$', '').strip() for f in fields if f.strip()]
                    
                    if len(fields) >= len(result['columns']):
                        row = {}
                        for j, col_name in enumerate(result['columns']):
                            if j < len(fields):
                                row[col_name] = fields[j]
                        result['data'].append(row)
            
            logger.info(f"解析完成：成功={result['success']}, 记录数={result['row_count']}, 实际数据={len(result['data'])}")
            
        except Exception as e:
            logger.error(f"响应解析失败：{e}")
            result['error'] = str(e)
        
        return result


class FluxWMSAPIClient:
    """fluxWMS API 客户端"""
    
    def __init__(self, config_file: str = 'config.json', use_template: bool = True):
        """
        初始化客户端
        
        Args:
            config_file: 配置文件路径
            use_template: 是否使用模板系统（默认 True）
        """
        self.config_file = config_file
        self.config = self._load_config()
        
        self.base_url = self.config['server']['url']
        self.host = self.config['server']['host']
        self.user_id = self.config.get('user_info', {}).get('user_id', '020029')
        
        # HTTP Session
        self.session = requests.Session()
        
        # 设置 Cookies
        if 'cookies' in self.config:
            for key, value in self.config['cookies'].items():
                self.session.cookies.set(key, value)
        
        # 设置 Headers
        if 'headers' in self.config:
            for key, value in self.config['headers'].items():
                self.session.headers[key] = value
        
        # 模板管理器
        self.use_template = use_template
        if self.use_template:
            try:
                from rcts_template_manager import RCTSTemplateManager
                self.template_mgr = RCTSTemplateManager()
                logger.info("已启用模板管理系统")
            except Exception as e:
                logger.warning(f"模板系统加载失败，将使用配置文件：{e}")
                self.use_template = False
                self.template_mgr = None
        else:
            self.template_mgr = None
        
        logger.info(f"初始化完成：user_id={self.user_id}, server={self.host}")
    
    def _load_config(self) -> Dict:
        """加载配置文件"""
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            logger.warning(f"配置文件不存在：{self.config_file}, 使用默认配置")
            return {
                'server': {
                    'url': 'http://wms.toread.com.cn:18686/fluxWmsV3Serv/sqlquery.do?reqvar=sqlQueryV1',
                    'host': 'wms.toread.com.cn:18686'
                },
                'user_info': {
                    'user_id': '020029'
                }
            }
    
    def _generate_request_params(self, rcts004: Optional[str] = None) -> Dict:
        """
        生成请求参数
        
        Args:
            rcts004: RCTS004 参数 (可选，如果不提供则使用配置文件中的)
            
        Returns:
            请求参数字典
        """
        # 当前时间戳
        timestamp = str(int(time.time() * 1000))
        
        # TORCS001: 用户信息 (动态生成)
        torcs001 = FluxWMSEncryption.encode_torcs001(self.user_id, timestamp)
        
        # TORCS002: 时间戳
        torcs002 = timestamp
        
        # TORCS003: MD5 签名
        torcs003 = FluxWMSEncryption.generate_torcs003(timestamp, self.user_id)
        
        # RCTS 参数：从配置文件获取固定值
        fixed_params = self.config.get('fixed_params', {})
        
        params = {
            'TORCS001': torcs001,
            'TORCS002': torcs002,
            'TORCS003': torcs003,
        }
        
        # 添加固定的 RCTS 参数
        for key, value in fixed_params.items():
            if value:  # 跳过空值
                params[key] = value
        
        # 覆盖 RCTS004 (如果提供)
        if rcts004:
            params['RCTS004'] = rcts004
        
        return params
    
    def query_with_template(self, template_name: str, days: Optional[int] = None, max_retries: int = 3) -> Optional[Dict]:
        """
        使用模板执行查询
        
        Args:
            template_name: 模板名称
            days: 天数（可选，默认为模板的默认天数）
            max_retries: 最大重试次数
            
        Returns:
            解析后的结果字典，失败返回 None
        """
        if not self.template_mgr:
            logger.error("模板系统未启用")
            return None
        
        # 从模板生成 RCTS004
        rcts004 = self.template_mgr.generate_by_days(template_name, days)
        
        if not rcts004:
            logger.error(f"模板不存在或生成失败：{template_name}")
            return None
        
        # 使用生成的 RCTS004 查询
        return self.query(rcts004, max_retries)
    
    def query(self, rcts004: Optional[str] = None, max_retries: int = 3) -> Optional[Dict]:
        """
        执行查询
        
        Args:
            rcts004: RCTS004 参数 (可选)
            max_retries: 最大重试次数
            
        Returns:
            解析后的结果字典，失败返回 None
        """
        url = self.base_url
        
        for attempt in range(max_retries):
            try:
                # 生成请求参数
                params = self._generate_request_params(rcts004)
                
                logger.info(f"发送请求 (尝试 {attempt + 1}/{max_retries})...")
                logger.debug(f"URL: {url}")
                logger.debug(f"TORCS001: {params['TORCS001'][:50]}...")
                logger.debug(f"TORCS002: {params['TORCS002']}")
                logger.debug(f"TORCS003: {params['TORCS003']}")
                
                # 发送 POST 请求
                response = self.session.post(
                    url,
                    data=params,
                    headers=self.session.headers,
                    timeout=30
                )
                
                logger.info(f"响应状态码：{response.status_code}")
                
                if response.status_code == 200:
                    # 解析响应
                    result = FluxWMSResponseParser.parse(response.text)
                    
                    if result['success']:
                        logger.info(f"OK 查询成功：{result['row_count']} 条记录")
                        return result
                    else:
                        logger.warning(f"✗ 查询失败：{result.get('message', 'Unknown error')}")
                        return None
                else:
                    logger.error(f"✗ HTTP 错误：{response.status_code}")
                    if attempt < max_retries - 1:
                        time.sleep(2)  # 等待 2 秒后重试
                    continue
                    
            except requests.exceptions.Timeout:
                logger.error(f"✗ 请求超时 (尝试 {attempt + 1}/{max_retries})")
                if attempt < max_retries - 1:
                    time.sleep(2)
                continue
                
            except requests.exceptions.RequestException as e:
                logger.error(f"✗ 请求异常：{e}")
                return None
                
            except Exception as e:
                logger.error(f"✗ 未知错误：{e}")
                return None
        
        logger.error(f"✗ 达到最大重试次数，放弃")
        return None
    
    def save_to_csv(self, data: Dict, filename: Optional[str] = None) -> str:
        """
        保存数据到 CSV 文件
        
        Args:
            data: 解析后的数据字典
            filename: 文件名 (可选，默认自动生成)
            
        Returns:
            保存的文件路径
        """
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'fluxwms_data_{timestamp}.csv'
        
        rows = data.get('data', [])
        if not rows:
            logger.warning("没有数据可保存")
            return ""
        
        # 获取列名
        fieldnames = data.get('columns', list(rows[0].keys()))
        
        # 写入 CSV
        with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
            writer.writeheader()
            writer.writerows(rows)
        
        logger.info(f"OK 数据已保存到：{filename}")
        return filename
    
    def save_to_json(self, data: Dict, filename: Optional[str] = None, pretty: bool = True) -> str:
        """
        保存数据到 JSON 文件
        
        Args:
            data: 解析后的数据字典
            filename: 文件名 (可选)
            pretty: 是否格式化输出
            
        Returns:
            保存的文件路径
        """
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'fluxwms_data_{timestamp}.json'
        
        # 写入 JSON
        with open(filename, 'w', encoding='utf-8') as f:
            if pretty:
                json.dump(data, f, ensure_ascii=False, indent=2)
            else:
                json.dump(data, f, ensure_ascii=False)
        
        logger.info(f"✓ 数据已保存到：{filename}")
        return filename


def main():
    """主函数"""
    print("=" * 80)
    print("fluxWMS API 自动查询和下载工具")
    print("=" * 80)
    print()
    
    # 创建客户端
    client = FluxWMSAPIClient()
    
    # 方法 1: 使用配置文件中的 RCTS004
    print("[1] 使用配置文件中的参数进行查询...")
    result = client.query()
    
    if result and result.get('success'):
        # 保存为 CSV
        csv_file = client.save_to_csv(result)
        print(f"✓ CSV 文件：{csv_file}")
        
        # 保存为 JSON
        json_file = client.save_to_json(result)
        print(f"✓ JSON 文件：{json_file}")
        
        # 显示前几条数据
        print("\n前 5 条数据预览:")
        print("-" * 80)
        for i, row in enumerate(result['data'][:5], 1):
            print(f"{i}. {row}")
        print("-" * 80)
        
        print(f"\n总计：{result['row_count']} 条记录，实际获取：{len(result['data'])} 条")
    else:
        print("✗ 查询失败，请检查网络连接或参数配置")
    
    print()
    print("=" * 80)
    print("提示:")
    print("  1. 如需更新 RCTS004，请从 Wireshark 复制最新值到 config.json")
    print("  2. 查看 fluxwms_api.log 获取详细日志")
    print("  3. 可以修改 config.json 中的 user_id 使用其他账户")
    print("=" * 80)


if __name__ == '__main__':
    main()
