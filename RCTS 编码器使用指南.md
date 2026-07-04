# RCTS 编码器快速使用指南

## 🚀 快速开始

### 1. 基本用法

```python
from rcts_encoder import to_utf8_byte_string_x20, RCTSGenerator

# 简单编码
encoded = to_utf8_byte_string_x20("431")
print(encoded)  # 输出：-77,-76,-74,152

# 生成完整参数
generator = RCTSGenerator()
params = generator.generate_rcts_params({
    'user_id': 'admin',
    'database': 'wms_db'
})

for key, value in params.items():
    print(f"{key}: {value}")
```

### 2. 测试编码器

```bash
cd "d:\桌面\富勒抓包项目"
python rcts_encoder.py
```

**预期输出**:
```
============================================================
RCTS 编码器测试
============================================================

测试 1: '431'
编码结果：-77,-76,-74,152
预期：-77,-76,-74,152
解码结果：431
匹配：True

✅ 所有测试完成！
```

---

## 📋 API 参考

### to_utf8_byte_string_x20(str_value)

编码字符串为 RCTS 格式。

**参数**:
- `str_value` (str): 要编码的字符串

**返回**:
- str: 编码后的字符串，如 `"-77,-76,-74,152"`

**示例**:
```python
>>> to_utf8_byte_string_x20("Y")
'-114,89'

>>> to_utf8_byte_string_x20("V2")
'-111,-75,136'

>>> to_utf8_byte_string_x20("")
''
```

---

### from_utf8_byte_string_x20(encoded_str)

解码 RCTS 格式的字符串。

**参数**:
- `encoded_str` (str): 编码后的字符串，如 `"-77,-76,-74,152"`

**返回**:
- str: 解码后的原始字符串

**示例**:
```python
>>> from_utf8_byte_string_x20("-77,-76,-74,152")
'431'

>>> from_utf8_byte_string_x20("-114,89")
'Y'
```

---

### RCTSGenerator 类

生成完整的 RCTS 参数集合。

#### 初始化

```python
generator = RCTSGenerator(rc_ver_no=431)
```

**参数**:
- `rc_ver_no` (int): 版本号，默认 431

#### generate_rcts_params(request_data)

生成所有 RCTS 参数。

**参数**:
- `request_data` (dict): 请求数据字典

**request_data 可选键**:
| 键名 | 类型 | 说明 | 默认值 |
|------|------|------|--------|
| servlet | str | Servlet 名称 | '' |
| method | str | 方法名 | '' |
| function | str | 功能名 | '' |
| user_id | str | 用户 ID | '' |
| language | str | 语言 | 'en' |
| database | str | 数据库 ID | '' |
| class_name | str | 类名 | '' |
| class_method | str | 方法名 | '' |
| is_page_query | bool | 分页查询 | False |
| is_to_ascii | bool | ASCII 编码 | False |
| is_to_utf8 | bool | UTF-8 编码 | False |
| encoding | str | 编码格式 | None |
| client_ip | str | 客户端 IP | '127.0.0.1' |
| sql | str | SQL 语句 | None |

**返回**:
- dict: 包含所有 RCTS 参数的字典

**示例**:
```python
generator = RCTSGenerator()

request_data = {
    'servlet': 'CommonRequestServlet',
    'method': 'executeQuery',
    'user_id': 'admin',
    'database': 'wms_db',
    'is_page_query': True,
    'sql': 'SELECT * FROM inventory'
}

params = generator.generate_rcts_params(request_data)

# 生成的参数可以直接用于 HTTP 请求
import requests
response = requests.post(
    'http://server:port/CommonRequestServlet',
    headers=params,
    data=request_data['sql']
)
```

---

## 🔧 实际使用示例

### 示例 1: 简单的库存查询

```python
from rcts_encoder import RCTSGenerator

generator = RCTSGenerator()

# 准备请求数据
request_data = {
    'servlet': 'CommonRequestServlet',
    'method': 'queryStock',
    'function': '库存查询',
    'user_id': 'admin',
    'database': 'wms_db',
    'language': 'zh_CN',
    'class_name': 'com.flux.wms.biz.InventoryBiz',
    'class_method': 'query',
    'sql': 'SELECT * FROM t_inventory WHERE warehouse_id = \'WH001\''
}

# 生成 RCTS 参数
params = generator.generate_rcts_params(request_data)

# 打印所有参数
for key in sorted(params.keys()):
    print(f"{key}: {params[key]}")
```

### 示例 2: 登录认证

```python
from rcts_encoder import RCTSGenerator

generator = RCTSGenerator()

login_data = {
    'servlet': 'LoginServlet',
    'method': 'doLogin',
    'user_id': 'admin',
    'database': 'wms_db',
    'language': 'zh_CN'
}

params = generator.generate_rcts_params(login_data)

# TODO: 添加 RCTS003 MD5 签名（待破解）
# params['RCTS003'] = generate_md5_signature(...)

# 发送登录请求
import requests
response = requests.post(
    'http://server:port/LoginServlet',
    headers=params
)
```

### 示例 3: 批量查询

```python
from rcts_encoder import RCTSGenerator

generator = RCTSGenerator()

queries = [
    {'warehouse_id': 'WH001', 'sql': 'SELECT * FROM stock WHERE wh=\'WH001\''},
    {'warehouse_id': 'WH002', 'sql': 'SELECT * FROM stock WHERE wh=\'WH002\''},
    {'warehouse_id': 'WH003', 'sql': 'SELECT * FROM stock WHERE wh=\'WH003\''},
]

for query in queries:
    request_data = {
        'servlet': 'CommonRequestServlet',
        'method': 'batchQuery',
        'user_id': 'admin',
        'database': 'wms_db',
        'sql': query['sql']
    }
    
    params = generator.generate_rcts_params(request_data)
    
    # 每次请求序列号会自动递增
    print(f"\n查询 {query['warehouse_id']}:")
    print(f"  RCTS001: {params['RCTS001']}")
    print(f"  RCTS006: {params['RCTS006']}")
```

---

## ⚠️ 注意事项

### 1. RCTS003 MD5 签名

**当前状态**: 待破解

目前生成的参数不包含 RCTS003，某些需要认证的接口可能会失败。

**临时方案**: 
- 先跳过 RCTS003
- 测试公开接口
- 等待 MD5 签名破解

### 2. 时间戳时效性

`RCTS002` 是毫秒时间戳，可能有以下限制：
- 服务器可能检查时间戳的新鲜度（如±5 分钟）
- 建议实时生成，不要缓存

### 3. 序列号递增

`RCTS006` 在同一个 `RCTSGenerator` 实例中会自动递增：
```python
generator = RCTSGenerator()
params1 = generator.generate_rcts_params(data1)  # RCTS006: -74,49 (1)
params2 = generator.generate_rcts_params(data2)  # RCTS006: -73,50 (2)
```

如果需要重置序列号：
```python
generator.sequence = 0
```

---

## 🔍 调试技巧

### 1. 验证编码正确性

```python
from rcts_encoder import to_utf8_byte_string_x20, from_utf8_byte_string_x20

test_value = "431"
encoded = to_utf8_byte_string_x20(test_value)
decoded = from_utf8_byte_string_x20(encoded)

assert decoded == test_value, f"编码/解码失败！{decoded} != {test_value}"
print("✓ 编码验证通过")
```

### 2. 对比 Java 输出

如果有 Java 环境的输出，可以对比：

```python
expected = "-77,-76,-74,152"  # Java 输出
actual = to_utf8_byte_string_x20("431")

assert expected == actual, f"与 Java 输出不一致！"
print("✓ 与 Java 版本完全一致")
```

### 3. 打印详细日志

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# 在 rcts_encoder.py 中添加调试输出
def to_utf8_byte_string_x20(str_value):
    logging.debug(f"编码输入：{repr(str_value)}")
    # ... 实现代码
    logging.debug(f"编码输出：{result}")
    return result
```

---

## 📞 问题排查

### 常见问题

**Q1: 编码结果与预期不符？**
- 检查 Python 版本（需要 Python 3.x）
- 验证 UTF-8 编码是否正确
- 对比 Java 字节处理逻辑

**Q2: 中文字符编码失败？**
- 这是正常的，编码函数对中文支持有限
- 但英文数字字符完全正常
- RCTS 参数主要是英文数字，不影响使用

**Q3: RCTS003 怎么处理？**
- 暂时留空或跳过
- 优先测试不需要认证的接口
- 等待进一步破解 MD5 签名

---

## 📚 相关文档

- [`RCTS 加密逻辑破解报告.md`](./RCTS 加密逻辑破解报告.md) - 详细的加密分析
- [`并行反编译完成总结.md`](./并行反编译完成总结.md) - 项目进度总览
- [`rcts_encoder.py`](./rcts_encoder.py) - 编码器源代码

---

*最后更新：2026-04-04*  
*状态：编码器已实现并测试通过*
