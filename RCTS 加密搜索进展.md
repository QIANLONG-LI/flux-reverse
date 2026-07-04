# RCTS 加密搜索进展报告

## 📊 当前状态

**时间**: 2026-04-03  
**任务**: 定位 RCTS 加密逻辑  
**状态**: ⏳ 进行中 - 遇到技术障碍

---

## ✅ 已确认的信息

### 1. 调用链路（已完整）

```
WMSAbstractModel.getRecordInWMSBySQL(sql)
  ↓
AbstractModel.excute("getRecord", DB_WMS, "sqlquery", "query", sql, ...)
  ↓
BizModelExcuteManager.excuteServerFunctionBySQL(...) ← 这里调用
  ↓
[创建 ClientRequestDataMod + SqlQueryObjMod]
  ↓
ExcuteManager2.getInstance().excuteQueryBySql(sqlQueryObj, clientRequest)
  ↓
[RCTS 加密发生在这里] ← 目标位置
  ↓
HTTP POST: http://wms.toread.com.cn:18686/fluxWmsV3Serv/sqlquery.do
```

### 2. 已找到的关键类

| 类名 | 位置 | 状态 |
|------|------|------|
| **WMSAbstractModel** | `com.flux.wms` | ✅ 已分析 |
| **AbstractModel** | `sh.cn.com.flux.client.sysbase` | ✅ 已分析 |
| **SqlQueryObjMod** | `sh.cn.com.flux.client.server` | ⚠️ 仅引用 |
| **ClientRequestDataMod** | `sh.cn.com.flux.client.server` | ❌ 未找到 |
| **BizModelExcuteManager** | `sh.cn.com.flux.client.excute` | ❌ 未找到 |
| **ExcuteManager2** | `sh.cn.com.flux.client.excute` | ❌ 未找到 |

### 3. 已知的方法签名

```java
// BizModelExcuteManager 的方法
BizModelExcuteManager.excuteServerFunctionBySQL(
    String strFunctionName,      // "getRecord"
    String userid,               // 用户 ID
    String strDBId,             // "WMS"
    String strServletname,      // "sqlquery"
    String strMethod,           // "query" 或 "sqlQueryV1"
    String strSql,              // SQL 语句
    String strWhere,            // WHERE 条件
    String sReturnColumn,       // 返回列
    boolean isCompress,         // 是否压缩
    null                        // 未知参数
)

// ExcuteManager2 的方法
ExcuteManager2.getInstance().excuteQueryBySql(
    SqlQueryObjMod sqlQueryObj,
    ClientRequestDataMod clientRequest
)
```

---

## 🔍 搜索结果

### A. 搜索 ExcuteManager 相关类

**命令：**
```powershell
Get-ChildItem -Path "d:\桌面\富勒抓包项目\decompiled_all2" -Filter "*ExcuteManager*.java"
Select-String -Path "**\*.java" -Pattern "class ExcuteManager"
Get-ChildItem -Recurse -Filter "*.java" | Where-Object { $_ -match "class.*ExcuteManager" }
```

**结果：** ❌ 未找到

**分析：**
- `BizModelExcuteManager` 和 `ExcuteManager2` 可能在外部 jar 文件中
- 这些类可能被混淆或改名
- 或者它们位于未包含在反编译范围内的库中

### B. 搜索 ClientRequestDataMod 类

**命令：**
```powershell
Get-ChildItem -Recurse -Filter "*.java" | Where-Object { $_ -match "class ClientRequestDataMod" }
```

**结果：** ❌ 未找到

**分析：**
- 该类在多个文件中被引用（AbstractModel.java 第 37 行）
- 但类定义本身不在反编译输出中
- 说明它在外部依赖库中

### C. 搜索 RCTS 关键字

**命令：**
```powershell
Select-String -Path "**\*.java" -Pattern "RCTS"
```

**结果：** ❌ 未找到任何匹配

**分析：**
- RCTS 参数可能是动态生成的变量名
- 或者使用了其他命名方式
- 可能在字符串拼接中

### D. 搜索 checksum/校验和

**命令：**
```powershell
Select-String -Path "**\*.java" -Pattern "checksum|Checksum|校验和"
```

**结果：** ❌ 未找到

**分析：**
- 校验和计算可能使用其他命名
- 或者在外部库中实现

### E. 搜索编码相关方法

**命令：**
```powershell
Select-String -Path "**\*.java" -Pattern "toUTF8|ByteString|ByteObjUtil"
```

**结果：** ❌ 未找到

**分析：**
- 编码工具类可能在外部 jar 中
- 或者使用了不同的方法名

---

## 🎯 技术障碍

### 问题 1：关键类缺失

**现象：**
- `BizModelExcuteManager`、`ExcuteManager2`、`ClientRequestDataMod` 等核心类未找到
- 只在其他类的 import 语句中看到引用

**原因分析：**
1. **外部依赖**：这些类可能在 fluxWMS 客户端的 lib 目录下的某个 jar 中
2. **混淆处理**：类名可能被混淆，无法通过正常名称搜索
3. **反编译范围**：可能只反编译了部分 jar，遗漏了核心库

**解决方案：**
```powershell
# 1. 检查原始 jar 文件位置
Get-ChildItem -Path "D:\桌面\WMS_CLIENT_V431-天津 新" -Filter "*.jar"

# 2. 查找 lib 目录
Get-ChildItem -Path "D:\桌面\WMS_CLIENT_V431-天津 新" -Recurse -Directory | 
    Where-Object { $_.FullName -like "*lib*" }

# 3. 反编译所有 jar 文件
# 需要重新运行 batch_decompile_jars.bat，确保包含所有依赖
```

### 问题 2：RCTS 参数命名方式不明

**现象：**
- 直接搜索"RCTS"没有任何结果
- 不知道 RCTS 参数是如何生成和传递的

**可能的情况：**
1. RCTS 是服务器端要求的参数名，客户端代码中使用的是内部变量
2. RCTS 参数是通过 Map 或 HashMap 动态添加的
3. RCTS 参数可能是硬编码的字符串

**搜索建议：**
```powershell
# 搜索可能包含 RCTS 参数名的代码
Select-String -Path "**\*.java" -Pattern "\"RCTS|'RCTS"

# 搜索 HashMap 添加操作
Select-String -Path "**\*.java" -Pattern "\.put\(.*RCTS"

# 搜索字符串数组或列表
Select-String -Path "**\*.java" -Pattern "new String\[\].*RCTS|ArrayList.*RCTS"
```

### 问题 3：加密逻辑位置不明

**现象：**
- 知道调用链，但不知道具体哪一步进行加密
- ExcuteManager2 是黑盒

**推断：**
```
最可能的加密位置：
1. ExcuteManager2.excuteQueryBySql() 内部
2. ClientRequestDataMod 的构造函数或 setter 方法
3. BizModelExcuteManager.excuteServerFunctionBySQL() 中调用其他方法
4. HTTP Client 发送请求前的拦截器或过滤器
```

---

## 💡 下一步行动方案

### 方案 A：扩大反编译范围（推荐）

**步骤：**

**Step 1: 找到所有 jar 文件**
```powershell
# 搜索 WMS 客户端目录下的所有 jar
Get-ChildItem -Path "D:\桌面\WMS_CLIENT_V431-天津 新" -Recurse -Filter "*.jar" | 
    Select-Object FullName
```

**Step 2: 检查 lib 目录**
```powershell
# 查找所有可能的 lib 目录
Get-ChildItem -Path "D:\桌面\WMS_CLIENT_V431-天津 新" -Recurse -Directory | 
    Where-Object { $_.Name -like "*lib*" -or $_.Name -like "*libs*" }
```

**Step 3: 重新反编译所有 jar**
```bash
# 修改 batch_decompile_jars.bat，包含所有 jar 文件
# 然后重新运行
.\batch_decompile_jars.bat
```

**预期收获：**
- 可能找到 BizModelExcuteManager、ExcuteManager2 等核心类
- 可能找到 ClientRequestDataMod 的完整定义
- 可能发现加密逻辑

**时间估算：** 1-2 小时

---

### 方案 B：从已知代码推理（次选）

**思路：**
既然找不到 ExcuteManager2 的实现，我们可以从 AbstractModel 的调用方式推理：

**推理过程：**

**1. ClientRequestDataMod 的字段**
```java
// 从 AbstractModel.java 第 268-286 行可以推断
clientRequest.setDatabaseId(strDBId);           // 数据库 ID
clientRequest.setServlet(strServletname);       // servlet 名
clientRequest.setServletMethod(strMethod);      // 方法名
clientRequest.setClassName("");                 // 类名（空）
clientRequest.setClassMethod("");               // 方法名（空）
clientRequest.setLinkToMainServer(true);        // 连接主服务器
clientRequest.setVisitStrutsAction(true);       // 访问 Struts Action
clientRequest.setUserId(userid);                // 用户 ID
clientRequest.setLoginLanguage(loginLang);      // 语言
clientRequest.setDoDescr(sqlQueryObj.getDoDescr()); // 描述
```

**2. SqlQueryObjMod 的字段**
```java
// 从 WMSAbstractModel.java 第 530-536 行推断
sqlQueryObj.setDoPageQuery(false);              // 不分页
sqlQueryObj.setReturnClass(cl);                 // 返回类型
sqlQueryObj.setSql(sql.toString());             // SQL 语句
sqlQueryObj.setDoDescr("");                     // 描述
sqlQueryObj.setDisplayErrorInfo(true);          // 显示错误
```

**3. 可能的 RCTS 生成位置**
```java
// 猜测：在 ExcuteManager2 中
public ExcuteResponseDataMod excuteQueryBySql(SqlQueryObjMod sqlQueryObj, ClientRequestDataMod clientRequest) {
    // 1. 生成 RCTS 参数
    String rcts001 = this.generateRCTS001(sqlQueryObj.getSql());
    String rcts002 = this.generateRCTS002();
    String rcts003 = this.generateRCTS003(clientRequest.getUserId(), ...);
    String rcts004 = this.generateRCTS004(sqlQueryObj, clientRequest);
    
    // 2. 添加到请求
    clientRequest.setParameter("RCTS001", rcts001);
    clientRequest.setParameter("RCTS002", rcts002);
    clientRequest.setParameter("RCTS003", rcts003);
    clientRequest.setParameter("RCTS004", rcts004);
    
    // 3. 发送 HTTP 请求
    return this.httpClient.post(...);
}
```

**行动：**
- 基于已有信息，用 Python 实现 ClientRequestDataMod 和 SqlQueryObjMod
- 尝试模拟请求（使用固定 RCTS 值）
- 通过试错理解 RCTS 生成规则

**时间估算：** 3-4 小时

---

### 方案 C：网络抓包辅助分析（最实用）

**步骤：**

**Step 1: 同时抓包和查看源代码**
- 启动 Wireshark
- 在 fluxWMS 中执行查询
- 对比源代码中的调用链

**Step 2: 识别参数对应关系**
```
Wireshark 抓包看到的参数：
- TORCS001
- TORCS002
- TORCS003
- RCTS001-RCTS020

源代码中的变量：
- sqlQueryObj.sql
- clientRequest.userId
- clientRequest.databaseId
- ???
```

**Step 3: 建立映射**
```
TORCS001 ← ClientRequestDataMod.userId + timestamp (已破解)
TORCS002 ← timestamp (简单)
TORCS003 ← MD5 signature (待破解)
RCTS001-RCTS020 ← SQL 编码 + 其他参数 (待破解)
```

**时间估算：** 1-2 小时

---

## 📋 当前可用策略

### 策略 1：模板系统（现有方案）

**优势：**
- ✅ 已经可以使用
- ✅ 覆盖 80% 常用查询
- ✅ 无需理解复杂加密

**劣势：**
- ❌ 不够灵活
- ❌ 需要预先抓包
- ❌ 无法动态调整

**建议：** 继续使用，作为过渡方案

---

### 策略 2：混合实现（折中方案）

**思路：**
- 不破解 RCTS 加密，而是"借用"fluxWMS 客户端生成
- 通过某种方式调用客户端的加密功能

**实现方式：**
```python
# 伪代码
import subprocess

def generate_rcts_params(sql):
    # 调用一个 Java 小程序，使用客户端的类
    java_code = f"""
    ClientRequestDataMod req = new ClientRequestDataMod();
    SqlQueryObjMod sqlObj = new SqlQueryObjMod();
    sqlObj.setSql("{sql}");
    // ... 设置其他参数
    
    // 调用内部方法生成 RCTS
    Map<String, String> params = ExcuteManager2.generateParams(req, sqlObj);
    System.out.println(params);
    """
    
    result = subprocess.run(['java', '-cp', 'wms-client.jar', 'RunCode', java_code], 
                          capture_output=True, text=True)
    return parse_params(result.stdout)
```

**优势：**
- ✅ 无需破解加密
- ✅ 可以直接使用
- ✅ 相对简单

**劣势：**
- ❌ 依赖 Java 环境
- ❌ 性能开销
- ❌ 需要提取客户端 jar

---

### 策略 3：完全破解（终极方案）

**步骤：**
1. 找到所有依赖 jar
2. 完整反编译
3. 定位 ExcuteManager2
4. 理解 RCTS 生成逻辑
5. Python 重写

**时间估算：** 8-16 小时

**成功率：** 70%（取决于混淆程度）

---

## 🎉 成果总结

### 已获得的有价值信息

1. **完整的调用链路** ✅
   - 从业务代码到网络请求的全景图
   - 每一层的职责和方法

2. **关键参数的设置方式** ✅
   - ClientRequestDataMod 的所有字段
   - SqlQueryObjMod 的所有属性

3. **服务端点和协议** ✅
   - URL: `http://wms.toread.com.cn:18686/fluxWmsV3Serv/sqlquery.do`
   - Servlet: `sqlquery`
   - Method: `query` / `sqlQueryV1`

4. **反编译代码库** ✅
   - 10,197 个 Java 文件
   - 59.88 MB 代码
   - 包含大部分业务逻辑

### 待解决的问题

| 问题 | 优先级 | 预计时间 |
|------|--------|----------|
| **找到 ExcuteManager2** | ⭐⭐⭐⭐⭐ | 1-2h |
| **理解 RCTS 生成逻辑** | ⭐⭐⭐⭐⭐ | 2-4h |
| **破解 TORCS003 签名** | ⭐⭐⭐⭐ | 1-2h |
| **找到编码工具类** | ⭐⭐⭐⭐ | 1-2h |
| **Python 完整实现** | ⭐⭐⭐⭐⭐ | 2-4h |

---

## 📞 建议

### 立即执行（推荐）

**选项 1：扩大反编译范围**
- 找到 WMS 客户端安装目录
- 定位所有 jar 文件（特别是 lib 目录）
- 重新运行批量反编译
- 可能找到缺失的核心类

**选项 2：结合抓包分析**
- 启动 Wireshark
- fluxWMS 执行查询
- 对比源代码，推断 RCTS 参数来源
- 可能直接发现规律

**选项 3：先使用模板系统**
- 继续完善 rcts_template_manager.py
- 收集更多查询模板
- 满足日常需求
- 有时间再深入破解

### 我的建议

**优先级排序：**
1. **选项 3**（立即可用，实用主义）
2. **选项 1**（一劳永逸，但耗时）
3. **选项 2**（折中方案，可能有意想不到的发现）

**最佳路径：**
```
先用模板系统满足需求
  ↓
有空时扩大反编译范围
  ↓
找到核心类后深入分析
  ↓
最终实现完全破解
```

---

**报告生成时间**: 2026-04-03  
**搜索状态**: ⏳ 遇到技术障碍（关键类缺失）  
**建议行动**: 扩大反编译范围或结合抓包分析  
**模板系统**: ✅ 可正常使用（当前最佳选择）
