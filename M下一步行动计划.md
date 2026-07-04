# 🔍 RCTS003 MD5 签名破解计划

## 当前状态

✅ **已完成**:
- RCTS001, RCTS002, RCTS004-RCTS020 编码逻辑已破解
- Python 编码器已实现并测试通过
- ByteObjUtil.toUTF8ByteStringX20() 算法完全透明

🔴 **待破解**:
- **RCTS003** - MD5 签名生成逻辑

---

## 🎯 RCTS003 分析

### 已知信息

根据代码分析和 HTTP 抓包数据：

1. **参数位置**: HTTP 请求头中的 `RCTS003`
2. **可能算法**: MD5
3. **出现场景**: 
   - 登录认证时必需
   - 某些敏感操作需要
   - 可能是可选参数（部分请求不需要）

### 可能的输入组合

MD5 签名通常由以下元素组合生成：

```
可能性 1: username + password
可能性 2: username + password + timestamp
可能性 3: username + password + timestamp + RCTS001
可能性 4: 固定密钥 + timestamp
可能性 5: 请求参数的某种组合 + 盐值
```

---

## 📋 破解步骤

### 步骤 1: 定位 MD5 相关代码 🔍

搜索以下关键字：

```bash
# 在 PowerShell 中
cd "d:\桌面\富勒抓包项目\decompiled_all_full"
Get-ChildItem -Recurse -Filter *.java | Select-String -Pattern "MessageDigest|MD5|digest" -Context 5,5

# 或针对特定目录
Select-String -Path "sh/cn/com/flux/client/**/*.java" -Pattern "MessageDigest|MD5"
```

重点关注：
- `AuthInfoManager.java` (登录认证)
- `HttpClientUtil.java` (工具类)
- 任何包含 `Security`, `Encrypt`, `Sign` 的类

### 步骤 2: 分析签名生成逻辑 🔬

找到 MD5 代码后，分析：

1. **输入参数**:
   ```java
   // 示例
   String input = userId + password + timestamp;
   byte[] hash = MessageDigest.digest(input.getBytes("UTF-8"));
   ```

2. **输出格式**:
   - 十六进制字符串？
   - Base64 编码？
   - 原始字节数组？

3. **附加处理**:
   - 是否有额外的编码步骤？
   - 是否使用 RCTS 编码？

### 步骤 3: 实现 Python 版本 🐍

```python
import hashlib

def generate_rcts003(user_id, password, timestamp=None):
    """
    生成 RCTS003 MD5 签名
    
    TODO: 需要根据 Java 代码调整输入组合
    """
    if timestamp is None:
        timestamp = str(int(time.time() * 1000))
    
    # 假设 1: username + password + timestamp
    input_str = f"{user_id}{password}{timestamp}"
    
    # 计算 MD5
    md5_hash = hashlib.md5(input_str.encode('utf-8')).hexdigest()
    
    return md5_hash

# 或者可能需要 RCTS 编码
def generate_rcts003_with_encoding(user_id, password, timestamp):
    from rcts_encoder import to_utf8_byte_string_x20
    
    input_str = f"{user_id}{password}{timestamp}"
    md5_hash = hashlib.md5(input_str.encode('utf-8')).hexdigest()
    
    # 再次编码
    return to_utf8_byte_string_x20(md5_hash)
```

### 步骤 4: 验证和调试 ✅

1. **对比测试**:
   ```python
   # Java 输出（从客户端抓取）
   java_output = "abc123..."
   
   # Python 输出
   python_output = generate_rcts003("admin", "password", "1775278067216")
   
   # 对比
   assert java_output == python_output
   ```

2. **真实请求测试**:
   ```python
   params = generator.generate_rcts_params(login_data)
   params['RCTS003'] = generate_rcts003(user_id, password, timestamp)
   
   response = requests.post(login_url, headers=params)
   
   if response.status_code == 200 and "success" in response.text:
       print("✓ MD5 签名正确！")
   else:
       print("✗ MD5 签名错误，需要调整")
   ```

---

## 🔎 搜索策略

### 策略 1: 直接搜索 MD5

```bash
cd "d:\桌面\富勒抓包项目"
grep -r "MessageDigest" decompiled_all_full --include="*.java"
grep -r "\.md5\|MD5" decompiled_all_full --include="*.java"
```

### 策略 2: 查找 AuthInfoManager

这个文件包含登录逻辑，最可能有 MD5 签名代码。

```bash
# 读取文件
cat decompiled_all_full/sh/cn/com/flux/client/fldialog/AuthInfoManager.java
```

重点查看：
- 登录方法
- 密码处理
- 请求参数设置

### 策略 3: 分析 HTTP 请求准备过程

查找所有设置 HTTP 请求头的代码：

```bash
grep -r "addRequestHeader.*RCTS" decompiled_all_full --include="*.java" -A 3 -B 3
```

这会显示所有 RCTS 参数的设置位置，可能包括 RCTS003。

---

## 💡 可能的突破点

### 突破点 1: AuthInfoManager.java 第 369-384 行

已知代码片段：
```java
post.setParameter("RCTS001", ByteObjUtil.toUTF8ByteStringX20(String.valueOf(rcVerNo)));
post.setParameter("RCTS002", ByteObjUtil.toUTF8ByteStringX20(useridtmp));
post.setParameter("RCTS003", ByteObjUtil.toUTF8ByteStringX20(encodeStr));
```

**关键**: `encodeStr` 是什么？

需要找到 `encodeStr` 的生成逻辑。

### 突破点 2: 密码字段处理

查看密码如何被处理：
```java
// 可能的代码模式
String encryptedPwd = encrypt(password);
post.setParameter("password", encryptedPwd);
```

### 突破点 3: 时间戳组合

```java
// 可能的代码模式
String timestamp = String.valueOf(System.currentTimeMillis());
String sign = userId + timestamp + secretKey;
String md5 = MD5(sign);
```

---

## 🧪 实验方案

### 实验 1: 捕获真实登录请求

使用 Wireshark 或 Fiddler 捕获登录时的完整 HTTP 请求：

```
POST /LoginServlet HTTP/1.1
Host: server:port
RCTS001: -77,-76,-74,152
RCTS002: 1775278067216
RCTS003: ???  ← 目标：获取这个值
...

Body: userid=admin&password=xxx
```

### 实验 2: 变化测试

保持其他参数不变，只改变一个变量：

**测试 1**: 相同用户名密码，不同时间
```
登录 1: RCTS003 = abc123
登录 2: RCTS003 = def456  ← 如果不同，说明包含时间戳
```

**测试 2**: 相同时间，不同密码
```
登录 1 (pwd=123): RCTS003 = xxx
登录 2 (pwd=456): RCTS003 = yyy  ← 如果不同，说明包含密码
```

### 实验 3: 暴力破解测试

尝试常见的 MD5 组合：

```python
test_cases = [
    lambda u,p,t: f"{u}{p}",
    lambda u,p,t: f"{u}:{p}",
    lambda u,p,t: f"{u}{p}{t}",
    lambda u,p,t: f"{t}{u}{p}",
    lambda u,p,t: f"{u}{t}",
    lambda u,p,t: f"{p}{t}",
]

for i, func in enumerate(test_cases):
    input_str = func("admin", "password", "1775278067216")
    md5 = hashlib.md5(input_str.encode()).hexdigest()
    print(f"方案{i+1}: {input_str} -> {md5}")
```

---

## 📊 进度追踪

| 步骤 | 状态 | 说明 |
|------|------|------|
| 搜索 MD5 相关代码 | ⏳ 待执行 | grep 搜索 |
| 分析 AuthInfoManager | ⏳ 待执行 | 登录逻辑 |
| 提取签名算法 | ⏳ 待执行 | 理解 Java 代码 |
| Python 实现 | ⏳ 待执行 | 编写代码 |
| 对比验证 | ⏳ 待执行 | 与 Java 输出对比 |
| 集成到爬虫 | ⏳ 待执行 | fluxwms_spider_v3.py |

---

## 🎯 成功标准

MD5 签名破解完成的标志：

1. ✅ 能够生成正确的 RCTS003
2. ✅ Python 输出与 Java 客户端一致
3. ✅ 登录请求返回成功
4. ✅ 能够访问需要认证的接口

---

## 🚀 后续影响

一旦 RCTS003 被破解：

1. **完全自动化**: 不再需要客户端
2. **Python 直连**: 纯 Python 实现所有功能
3. **定时任务**: 可以部署到服务器自动运行
4. **数据分析**: 自由查询和分析 WMS 数据

---

## 📞 需要的资源

1. **Java 源代码**: 已反编译完成
2. **HTTP 抓包数据**: Wireshark 捕获的真实请求
3. **测试账号**: fluxWMS 系统的登录凭证
4. **Python 环境**: 已配置完成

---

*创建时间：2026-04-04*  
*状态：等待执行搜索和分析*  
*下一步：立即搜索 MD5 相关代码*
