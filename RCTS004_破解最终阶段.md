# 🎯 RCTS004 破解最终阶段 - 反编译指南

## ✅ 已完成的工作

### 1. 样本分析 ✓
- 收集了 3 个 RCTS004 样本
- 发现校验和公式：`6800 - 天数`
- 确认相同查询条件生成相同 RCTS004

### 2. 代码定位 ✓
- 找到包含关键字符串的 JAR 文件
- 定位到 4 个关键类：
  ```
  HttpClientManager.class (包含 RCTS + TORCS)
  HttpClientManager2.class (包含 RCTS + TORCS)
  RCHCValue.class (包含 RCTS 常量)
  AuthInfoManager.class (包含 sqlquery)
  ```

### 3. 文件提取 ✓
- 已提取所有关键 class 文件
- 输出目录：`D:\桌面\富勒抓包项目\extracted_classes\`

---

## 🔍 下一步：查看源码

### 方法 A: 使用在线反编译器（最简单）⭐

1. 访问：http://www.javadecompilers.com/
2. 上传这些文件：
   ```
   extracted_classes\sh\cn\com\flux\client\server\HttpClientManager.class
   extracted_classes\sh\cn\com\flux\client\constant\RCHCValue.class
   ```
3. 下载反编译后的 Java 源码
4. 发送给我分析

### 方法 B: 使用 dnSpy（推荐）⭐⭐⭐

1. **下载 dnSpy**:
   - 官网：https://github.com/dnSpy/dnSpy/releases
   - 下载 `dnSpy-net-win64.zip`

2. **打开 class 文件**:
   - 运行 dnSpy.exe
   - File → Open
   - 选择这些文件：
     ```
     HttpClientManager.class
     HttpClientManager2.class  
     RCHCValue.class
     ```

3. **查看源码**:
   - 展开左侧树形结构
   - 双击类名查看反编译代码
   - 截图或复制代码发给我

### 方法 C: 使用 JD-GUI（专业 Java 反编译）⭐⭐

1. 下载：http://java-decompiler.github.io/
2. 打开 JAR 文件或 class 文件
3. 直接查看源码

---

## 💡 预测的关键代码

### 在 HttpClientManager.java 中

```java
public class HttpClientManager {
    
    // ⭐ 这个函数生成 RCTS004
    private String generateRCTS004(Map<String, Object> conditions) {
        // 可能逻辑：
        // 1. 从 RCHCValue 获取模板数组
        // 2. 根据条件修改特定位置
        // 3. 计算校验和
        // 4. URL 编码返回
    }
    
    // ⭐ 这个函数生成 TORCS001
    private String encodeTORCS001(String userId, long timestamp) {
        // 我们已经知道算法：
        // "020029_____1775229804179" 
        // → ASCII 码 → Hex → Base64
    }
    
    // ⭐ 这个函数可能是完整的请求构建
    public HttpResponse sendQueryRequest() {
        String rcts004 = generateRCTS004(queryConditions);
        String torcs001 = encodeTORCS001(userId, System.currentTimeMillis());
        
        // 构建 HTTP POST 请求
        // ...
    }
}
```

### 在 RCHCValue.java 中

```java
public class RCHCValue {
    // ⭐ 可能是固定的 RCTS 模板
    public static final int[] RCTS_TEMPLATE = {
        -57, -108, -94, -101, ..., 6798
    };
    
    // ⭐ 校验和基准值
    public static final int CHECKSUM_BASE = 6800;
    
    // ⭐ 分隔符常量
    public static final int[] SEPARATOR = {-59, -57, -122, -140};
}
```

---

## 🎯 查找重点

在反编译后的代码中，重点找这些：

### 1. 固定数组定义
```java
int[] values = new int[]{-57, -108, -94, ...};
```

### 2. 校验和计算
```java
int checksum = 6800 - days;
array[array.length - 1] = checksum;
```

### 3. 日期编码
```java
// 查找如何处理日期的
String dateStr = dateFormat.format(date);
byte[] dateBytes = dateStr.getBytes();
```

### 4. URL 编码
```java
String encoded = URLEncoder.encode(rctsString, "UTF-8");
```

---

## 📋 行动清单

### 你现在要做的：

**步骤 1**: 反编译 class 文件（5 分钟）
- [ ] 用上述任一方法反编译
- [ ] 获得 Java 源码

**步骤 2**: 找到关键函数（10 分钟）
- [ ] 定位 `generateRCTS004()` 或类似函数
- [ ] 查看 RCHCValue 中的常量数组

**步骤 3**: 理解算法（15 分钟）
- [ ] 看懂如何从模板生成 RCTS004
- [ ] 理解校验和计算
- [ ] 找出日期编码方式

**步骤 4**: Python 重写（20 分钟）
- [ ] 我帮你用 Python 实现相同逻辑
- [ ] 集成到 fluxwms_api_client.py
- [ ] 测试动态生成

---

## 🚀 预期结果

成功破解后，你将能够：

```python
from fluxwms_api_client import FluxWMSEncryption

# 完全动态生成 RCTS004
generator = FluxWMSEncryption()

# 任意查询条件
rcts004 = generator.generate_rcts004(
    start_date="2026-04-01",
    end_date="2026-04-05",
    warehouse="KJWMS"
)

# 直接使用，无需抓包！
result = client.query(rcts004)
```

---

## ❓ 你的选择

**请告诉我你打算用哪种方法反编译？**

A. 在线工具（最快，5 分钟）  
B. dnSpy（最推荐，功能强大）  
C. JD-GUI（专业）  
D. 都不想弄，你帮我搞定  

选择后我会给你详细的操作指导！
