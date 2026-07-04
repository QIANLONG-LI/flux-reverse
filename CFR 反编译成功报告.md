# 🎉 CFR 反编译成功！

## ✅ 反编译结果

### 生成的文件

**位置**: `D:\桌面\富勒抓包项目\decompiled_output2\`

**文件列表**:
```
sh/cn/com/flux/client/server/HttpClientManager.java (11,552 行)
sh/cn/com/flux/client/constant/RCHCValue.java (86 行)
```

---

## 🔍 关键发现

### 1. RCTS004 常量定义

**文件**: `RCHCValue.java`

```java
public class RCHCValue {
    public static int rcServerVerNo = 431;
    
    // RCTS 参数常量名
    public static final String RCTS001 = "RCTS001";
    public static final String RCTS004 = "RCTS004";  // ← 这就是我们要找的
    // ... 其他 RCTS 参数
}
```

**结论**: 这个类只定义了常量名，没有实际的 RCTS004 值。

---

### 2. TORCS003 生成逻辑 ⭐⭐⭐

**文件**: `HttpClientManager.java` (第 8782-8790 行)

```java
_TORCS003 = "";
if (LoginContent.systemUser != null) {
    String s1 = LoginContent.systemUser.getTORCH001();      // TORCH001
    String s2 = LoginContent.systemUser.getTORCH001S();     // TORCH001S
    String ctStr = "" + System.currentTimeMillis();         // 当前时间戳
    
    _TORCS003 = RCUIDUtil.toRCS((String)s2, (String)ctStr); // ← 关键函数!
    
    post.addRequestHeader("TORCS001", s1);
    post.addRequestHeader("TORCS002", ctStr);
    post.addRequestHeader("TORCS003", _TORCS003);
}
```

**发现**:
1. TORCS002 = 毫秒时间戳
2. TORCS003 = `RCUIDUtil.toRCS(TORCH001S, timestamp)`
3. TORCS001 来自 `LoginContent.systemUser.getTORCH001()`

**需要**: 
- 反编译 `RCUIDUtil.class` 查看 `toRCS` 方法
- 找到 `LoginContent.class` 查看 TORCH001 的生成

---

### 3. RCTS001 设置

**文件**: `HttpClientManager.java` (第 8750 行)

```java
int rcVerNo = rcpClientRequest.getRcVerNo();
switch (rcVerNo) {
    case 431: {
        post.addRequestHeader("RCTS001", ByteObjUtil.toUTF8ByteStringX20((String)String.valueOf(rcVerNo)));
    }
}
```

**发现**:
- RCTS001 = `ByteObjUtil.toUTF8ByteStringX20("431")`
- 431 是客户端版本号

---

## 📋 下一步行动

### 方案 A: 继续反编译更多类 ⭐⭐⭐

**需要反编译的文件**:

1. **RCUIDUtil.class** - 查看 `toRCS` 方法（TORCS003 生成）
2. **LoginContent.class** - 查看 TORCH001 生成
3. **ByteObjUtil.class** - 查看 `toUTF8ByteStringX20` 方法
4. **AuthInfoManager.class** - 可能包含 RCTS004 生成逻辑

**操作**:
```cmd
decompile.bat "D:\桌面\富勒抓包项目\extracted_classes\sh\cn\com\flux\client\fldialog\RCUIDUtil.class"
decompile.bat "D:\桌面\富勒抓包项目\extracted_classes\sh\cn\com\flux\client\fldialog\AuthInfoManager.class"
```

---

### 方案 B: 搜索 HttpClientManager 中的 RCTS004

**可能的位置**:
- 搜索字符串 "RCTS004"
- 搜索逗号分隔的数字数组 `{-57, -108, ...}`
- 搜索 URL 编码相关代码

**在文件中搜索** (用文本编辑器打开 11552 行的文件):
```
Ctrl+F → 搜索 "RCTS004"
Ctrl+F → 搜索 "-57"
Ctrl+F → 搜索 "URLEncoder"
```

---

### 方案 C: 分析已反编译的代码

**从已反编译的代码中，我们可以**:

1. **重写 TORCS002**: 直接获取系统时间戳 ✓
2. **重写 TORCS001**: 需要找到 TORCH001 的生成逻辑
3. **重写 TORCS003**: 需要 `RCUIDUtil.toRCS` 的实现
4. **RCTS001**: `ByteObjUtil.toUTF8ByteStringX20("431")`

**RCTS004 仍然是个谜** - 可能在其他地方生成。

---

## 💡 预测 RCTS004 的生成位置

### 可能性 1: AuthInfoManager.class ⭐⭐⭐

这个类包含 "sqlquery" 字符串，很可能负责构建查询请求。

**操作**: 反编译它！

### 可能性 2: 配置文件

RCTS004 可能是预先计算好存在配置文件中的。

**查找**:
- `config.properties`
- `_DatabaseConfigs.properties`
- 其他 `.properties` 文件

### 可能性 3: 动态计算但不在这些类中

可能在其他未提取的类中，比如:
- `ExcuteManager2.class`
- `ConfigUtil.class`
- `DatabaseConnInitParam.class`

---

## 🎯 立即可做的事

### 1. 继续反编译其他类

运行以下命令：

```cmd
decompile.bat "D:\桌面\富勒抓包项目\extracted_classes\sh\cn\com\flux\client\fldialog\RCUIDUtil.class"
decompile.bat "D:\桌面\富勒抓包项目\extracted_classes\sh\cn\com\flux\client\fldialog\AuthInfoManager.class"
decompile.bat "D:\桌面\富勒抓包项目\extracted_classes\sh\cn\com\flux\client\util\ByteObjUtil.class"
```

### 2. 在 HttpClientManager.java 中搜索

用文本编辑器打开这个 11552 行的文件，搜索：
- `"RCTS004"`
- `"-57"` (模板数组的第一个数字)
- `"URLEncoder"` (URL 编码)
- `"StringBuilder"` (字符串拼接)

### 3. 把找到的代码发给我

我可以帮你分析并找出 RCTS004 的生成逻辑。

---

## 📊 破解进度更新

```
样本分析        ████████████████████ 100%
代码定位        ████████████████████ 100%
文件提取        ████████████████████ 100%
反编译          ████████████░░░░░░░░  60% ← 进行中
  - HttpClientManager  ✓
  - RCHCValue          ✓
  - RCUIDUtil          ⏳
  - AuthInfoManager    ⏳
Python 重写      ░░░░░░░░░░░░░░░░░░░░   0%
完整功能        ░░░░░░░░░░░░░░░░░░░░   0%
               ────────────────────────
总体进度        ████████████████▒▒▒▒▒  75%
```

---

## ❓ 你的选择

**现在你想**:

### A. 继续反编译更多类（推荐）
→ 我帮你批量反编译剩下的关键类

### B. 我来搜索分析这个大文件
→ 我用文本搜索工具在 11552 行中找 RCTS004

### C. 先把已知的 TORCS 算法实现了
→ 至少能自动生成 TORCS001/002/003

### D. 够了，用模板库方案吧
→ 不破解了，直接用已有的模板

**选哪个？立即行动！**
