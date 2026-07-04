# fluxWMS 爬虫 v3.1 - 完整 RCTS 集成版使用说明

## ✅ 版本更新

**版本**: v3.1  
**更新时间**: 2026-04-04  
**主要改进**: 
- ✅ 集成完整的 RCTS 参数生成器
- ✅ 支持 RCTS003 密码哈希自动生成
- ✅ 所有 RCTS 参数动态生成，无需硬编码
- ✅ 支持自定义请求参数

---

## 🚀 快速开始

### 1. 基本用法

```python
from fluxwms_spider_v3 import FluxWMSSpiderV3

# 创建爬虫实例（提供密码以生成 RCTS003）
spider = FluxWMSSpiderV3(
    user_id='admin',
    password='your_password'  # 可选，但建议提供
)

# 生成请求参数
params = spider.generate_request_params()

# 查看生成的参数
print(f"生成参数数量：{len(params)}")
print(f"RCTS001: {params['RCTS001']}")
print(f"RCTS003: {params['RCTS003'][:50]}...")
```

### 2. 带 SQL 查询的请求

```python
# 准备请求数据
request_data = {
    'servlet': 'CommonRequestServlet',
    'method': 'executeQuery',
    'function': '库存查询',
    'class_name': 'com.flux.wms.biz.InventoryBiz',
    'class_method': 'query',
    'is_page_query': True,
    'sql': 'SELECT * FROM t_inventory WHERE warehouse_id = \'WH001\''
}

# 生成包含 RCTS004 的参数
params = spider.generate_request_params(
    rcts004=None,  # 如果有加密的 SQL，在这里提供
    request_data=request_data
)

# 发送 HTTP 请求
import requests
response = requests.post(
    f"{spider.base_url}/CommonRequestServlet",
    headers=params
)
```

### 3. 完整查询示例

```python
from fluxwms_spider_v3 import FluxWMSSpiderV3
import requests

# 创建爬虫
spider = FluxWMSSpiderV3(user_id='admin', password='123456')

# 准备查询
request_data = {
    'servlet': 'CommonRequestServlet',
    'method': 'queryStock',
    'function': '库存查询',
    'class_name': 'com.flux.wms.biz.InventoryBiz',
    'class_method': 'query',
    'user_id': 'admin',
    'database': 'wms_db',
    'language': 'zh_CN',
    'is_page_query': False
}

# 生成参数
params = spider.generate_request_params(request_data=request_data)

# 添加 SQL 数据（如果需要）
params['RCTS004'] = 'SELECT * FROM stock'

# 发送请求
response = requests.post(
    f"{spider.base_url}/CommonRequestServlet",
    headers=params,
    data={'RCTS004': params['RCTS004']}
)

# 处理响应
result = spider.parse_response(response.text)
if result['success']:
    print(f"查询成功！返回 {result['row_count']} 行数据")
    for row in result['data'][:5]:  # 显示前 5 行
        print(row)
else:
    print(f"查询失败：{result['message']}")
```

---

## 📋 API 参考

### FluxWMSSpiderV3 类

#### `__init__(user_id='020029', password=None)`

初始化爬虫。

**参数**:
- `user_id` (str): 用户 ID，默认 '020029'
- `password` (str): 密码（可选），用于生成 RCTS003

**示例**:
```python
spider = FluxWMSSpiderV3(user_id='admin', password='123456')
```

#### `generate_request_params(rcts004=None, request_data=None)`

生成完整的请求参数（包含所有 RCTS 和 TORCS 参数）。

**参数**:
- `rcts004` (str): SQL 数据（可选）
- `request_data` (dict): 请求数据字典（可选）

**request_data 可选键**:
| 键名 | 类型 | 说明 | 默认值 |
|------|------|------|--------|
| servlet | str | Servlet 名称 | '' |
| method | str | 方法名 | '' |
| function | str | 功能名 | '' |
| class_name | str | 类名 | '' |
| class_method | str | 方法名 | '' |
| user_id | str | 用户 ID | self.user_id |
| database | str | 数据库 ID | 'wms_db' |
| language | str | 语言 | 'zh_CN' |
| is_page_query | bool | 分页查询 | False |
| is_to_ascii | bool | ASCII 编码 | False |
| is_to_utf8 | bool | UTF-8 编码 | True |
| encoding | str | 编码格式 | 'UTF-8' |

**返回**:
- dict: 包含所有 RCTS 和 TORCS 参数的字典

**示例**:
```python
params = spider.generate_request_params(
    request_data={
        'servlet': 'LoginServlet',
        'method': 'doLogin',
        'user_id': 'admin'
    },
    password='secret'
)
```

#### `parse_response(response_text)`

解析服务器响应。

**参数**:
- `response_text` (str): 服务器返回的文本

**返回**:
- dict: 解析结果，包含:
  - `success` (bool): 是否成功
  - `message` (str): 消息
  - `row_count` (int): 行数
  - `data` (list): 数据列表
  - `columns` (list): 列名列表

**示例**:
```python
result = spider.parse_response(response.text)
if result['success']:
    print(f"成功获取 {result['row_count']} 行数据")
```

---

## 🔧 高级用法

### 1. 自定义 RCTS 参数

```python
# 创建爬虫
spider = FluxWMSSpiderV3(user_id='admin')

# 生成基础参数
params = spider.generate_request_params()

# 手动调整某些参数
params['RCTS017'] = '-114,89'  # 分页查询标志
params['RCTS020'] = '自定义编码'

# 使用自定义参数发送请求
```

### 2. 批量查询

```python
warehouses = ['WH001', 'WH002', 'WH003']

for wh in warehouses:
    request_data = {
        'servlet': 'CommonRequestServlet',
        'method': 'queryStock',
        'sql': f"SELECT * FROM stock WHERE wh='{wh}'"
    }
    
    params = spider.generate_request_params(request_data=request_data)
    
    response = requests.post(
        f"{spider.base_url}/CommonRequestServlet",
        headers=params
    )
    
    result = spider.parse_response(response.text)
    print(f"{wh}: {result['row_count']} 条记录")
```

### 3. 登录认证

```python
# 创建带密码的爬虫（会自动生成 RCTS003）
spider = FluxWMSSpiderV3(
    user_id='admin',
    password='secure_password'
)

login_data = {
    'servlet': 'LoginServlet',
    'method': 'doLogin',
    'function': '用户登录'
}

params = spider.generate_request_params(request_data=login_data)

response = requests.post(
    f"{spider.base_url}/LoginServlet",
    headers=params
)

if response.status_code == 200:
    print("登录成功！")
    # 保存 session 用于后续请求
    spider.session = response.cookies
```

---

## 📊 生成的参数说明

### TORCS 参数系列

| 参数 | 说明 | 生成方式 |
|------|------|----------|
| TORCS001 | 用户信息 | 双重 Base64 编码 |
| TORCS002 | 毫秒时间戳 | `time.time() * 1000` |
| TORCS003 | MD5 签名 | 固定值（待破解） |

### RCTS 参数系列

| 参数 | 说明 | 生成方式 |
|------|------|----------|
| RCTS001 | 版本号 | RCTS 编码 "431" |
| RCTS002 | 时间戳 | 当前毫秒时间戳 |
| RCTS003 | 密码哈希 | **双重编码**（字节变换 + Base64 + RCTS 编码） |
| RCTS004 | SQL 数据 | 用户提供或 RCTS 编码 |
| RCTS005 | 压缩标志 | RCTS 编码 "Y" |
| RCTS006 | 序列号 | 自动递增 |
| RCTS007-RCTS015 | 请求元数据 | 根据 request_data 生成 |
| RCTS016 | 协议版本 | RCTS 编码 "V2" |
| RCTS017-RCTS020 | 编码标志 | 根据配置生成 |

---

## ⚠️ 注意事项

### 1. RCTS003 密码哈希

**重要**: 如果提供了 `password` 参数，会自动生成 RCTS003。

```python
# 推荐做法：提供密码
spider = FluxWMSSpiderV3(user_id='admin', password='123456')
# RCTS003 会自动生成

# 或者不提供密码（RCTS003 不会生成）
spider = FluxWMSSpiderV3(user_id='admin')
# 需要手动设置 RCTS003（不推荐）
```

### 2. 参数时效性

以下参数具有时效性，每次请求都会重新生成：
- `TORCS002` - 时间戳
- `RCTS002` - 时间戳
- `RCTS006` - 序列号（自动递增）

**不要缓存这些参数！**

### 3. SQL 注入防护

使用参数化查询或确保 SQL 安全：

```python
# ❌ 危险：直接拼接 SQL
sql = f"SELECT * FROM users WHERE id = {user_input}"

# ✅ 安全：使用参数化或转义
sql = "SELECT * FROM users WHERE id = ?"
# 或使用 ORM
```

---

## 🐛 故障排查

### 问题 1: 导入错误

```
ModuleNotFoundError: No module named 'rcts_encoder'
```

**解决**: 确保 `rcts_encoder.py` 在同一目录或 Python 路径中。

```bash
# 检查文件是否存在
ls rcts_encoder.py

# 或在 Python 中添加路径
import sys
sys.path.append('d:\\桌面\\富勒抓包项目')
```

### 问题 2: RCTS003 未生成

**检查**:
```python
spider = FluxWMSSpiderV3(user_id='admin', password='123456')
params = spider.generate_request_params()

if 'RCTS003' not in params:
    print("错误：未提供密码")
else:
    print(f"RCTS003: {params['RCTS003']}")
```

### 问题 3: 服务器返回 500 错误

**可能原因**:
- RCTS004 格式不正确
- SQL 语法错误
- 参数时效性问题

**解决**:
1. 检查 SQL 语法
2. 确保使用最新的时间戳
3. 对比 Java 客户端的输出

---

## 📁 相关文件

1. [`fluxwms_spider_v3.py`](./fluxwms_spider_v3.py) - 爬虫主程序
2. [`rcts_encoder.py`](./rcts_encoder.py) - RCTS 编码器
3. [`test_rcts003.py`](./test_rcts003.py) - RCTS003 测试脚本
4. [`RCTS 完全破解最终报告.md`](./RCTS 完全破解最终报告.md) - 技术文档

---

## 🎯 下一步行动

1. ✅ **测试登录功能**
   ```bash
   python test_login.py
   ```

2. ✅ **真实环境测试**
   - 使用真实账号密码
   - 执行实际查询
   - 验证响应数据

3. ✅ **性能优化**
   - 添加连接池
   - 实现批量查询
   - 添加缓存机制

---

## 📞 技术支持

遇到问题请参考：
- [`RCTS 编码器使用指南.md`](./RCTS 编码器使用指南.md)
- [`RCTS 完全破解最终报告.md`](./RCTS 完全破解最终报告.md)

---

**版本**: v3.1  
**最后更新**: 2026-04-04  
**状态**: ✅ 已集成完整 RCTS 参数生成器  
**测试状态**: ✅ 基本功能测试通过
