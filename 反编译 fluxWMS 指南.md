# 🔍 fluxWMS 反编译破解指南

## 📂 目标文件信息

**位置**: `D:\桌面\WMS_CLIENT_V431-天津 新\fluxWMS.exe`
**大小**: 56.0 KB
**类型**: Eclipse RCP 应用程序（Java）

---

## 🛠️ 所需工具

### 1. dnSpy (推荐)
- **用途**: .NET/Java 反编译器
- **下载**: https://github.com/dnSpy/dnSpy/releases
- **用法**: 直接打开 fluxWMS.exe

### 2. JD-GUI (备用)
- **用途**: Java 反编译器
- **网站**: http://java-decompiler.github.io/

### 3. JAD (老牌)
- **用途**: Java 反编译命令行工具

---

## 🎯 反编译步骤

### 步骤 1: 用 dnSpy 打开 exe

1. 下载并运行 dnSpy
2. File → Open → 选择 `fluxWMS.exe`
3. 等待加载完成

### 步骤 2: 搜索关键代码

在 dnSpy 的搜索框中输入以下关键词：

#### A. 搜索 RCTS 相关
```
RCTS
RCTS004
sqlquery
ReqVar
```

#### B. 搜索 HTTP 请求
```
HttpClient
POST
fluxWmsV3Serv
Content-Length
```

#### C. 搜索加密相关
```
encrypt
encode
base64
checksum
```

### 步骤 3: 定位关键类

根据之前的分析，重点查找：

1. **HTTP 请求发送类**
   - 包含 `POST /fluxWmsV3Serv/sqlquery.do`
   - 设置 RCTS 参数的地方

2. **参数生成类**
   - 生成 RCTS001-020 的方法
   - 特别是 RCTS004 的生成逻辑

3. **时间戳相关**
   - TORCS002 = 毫秒时间戳
   - 可能有时效性计算

---

## 💡 重点关注的代码模式

### 模式 1: RCTS004 生成

```java
// 可能的代码形式
String rcts004 = generateRCTS004(queryConditions);
String encoded = URLEncoder.encode(rcts004, "UTF-8");
```

### 模式 2: 数组拼接

```java
// 从样本看，RCTS004 是逗号分隔的整数数组
StringBuilder sb = new StringBuilder();
for (int value : values) {
    sb.append(value).append(",");
}
```

### 模式 3: 校验和计算

```java
// 末尾数字 = 6800 - 天数
int checksum = 6800 - days;
values[values.length - 1] = checksum;
```

---

## 🔬 已知的线索

### 线索 1: 固定模板结构
- 90% 的数字是固定的
- 只有少数位置随查询条件变化

### 线索 2: 校验和公式
```
校验和 = 6800 - 天数
```

### 线索 3: 变化区域
- 位置 351-393 是主要变化区
- 可能包含日期编码

### 线索 4: 分隔符模式
```
[-59, -57, -122, -140] 出现 12 次
可能是字段分隔符
```

---

## 📋 反编译检查清单

### ✅ 任务 1: 找到 RCTS004 生成函数
- [ ] 定位生成方法
- [ ] 查看输入参数
- [ ] 理解编码逻辑

### ✅ 任务 2: 找出固定模板来源
- [ ] 是否有硬编码的数组
- [ ] 是否从配置文件读取
- [ ] 是否是计算得出

### ✅ 任务 3: 破解日期编码
- [ ] 找到日期处理代码
- [ ] 查看如何转换为数字
- [ ] 理解映射关系

### ✅ 任务 4: 逆向校验和算法
- [ ] 确认公式 `6800 - 天数`
- [ ] 查找是否有其他校验
- [ ] 理解验证逻辑

---

## 🚀 实用技巧

### 技巧 1: 使用反编译搜索

在 dnSpy 中按 `Ctrl+Shift+F` 全局搜索：
```
"RCTS004"
"sqlquery.do"
"Content-Length"
```

### 技巧 2: 查看字符串引用

右键点击字符串 → "Find References"
可以找到所有使用该字符串的地方

### 技巧 3: 跟踪调用链

找到关键方法后：
1. 右键 → "Analyze" 
2. 查看 "Called By" (谁调用它)
3. 查看 "Calls" (它调用谁)

### 技巧 4: 导出源码

dnSpy 支持导出为 C#/Java 项目：
- File → Save Module
- 选择语言（Java/C#）
- 可以慢慢研究

---

## 🎯 预期成果

### 阶段 1: 理解加密原理
- 知道 RCTS004 如何生成
- 理解每个字段的含义

### 阶段 2: Python 重写
- 用 Python 实现相同的算法
- 能够动态生成任意条件的 RCTS004

### 阶段 3: 集成到脚本
- 更新 `fluxwms_api_client.py`
- 实现完全动态查询

---

## ⚠️ 注意事项

1. **法律风险**: 仅供学习研究使用
2. **备份原文件**: 不要修改原始 exe
3. **保密**: 不要公开传播反编译结果

---

## 📞 下一步行动

**现在请你**:

1. 下载 dnSpy
2. 打开 `fluxWMS.exe`
3. 搜索 "RCTS" 或 "sqlquery"
4. 截图发给我
5. 我帮你分析关键代码

或者告诉我你想先做什么？
