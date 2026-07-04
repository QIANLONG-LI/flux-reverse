# 🌐 Java 反编译 - 在线工具教程

## ⚠️ 重要说明

**dnSpy 和 ILSpy 是用于.NET 程序的，不适用于 Java！**

fluxWMS 是 Java 应用（Eclipse RCP），需要使用**Java 专用反编译器**。

---

## ✅ 方案 A: 使用在线工具（最简单，5 分钟）⭐⭐⭐

### 步骤 1: 访问网站

打开浏览器，访问以下任一网站：

**首选**: https://www.decompiler.com/  
**备用**: http://www.javadecompilers.com/  
**备用**: https://www.online-decompiler.com/

---

### 步骤 2: 上传文件

以 `decompiler.com` 为例：

1. **点击 "Choose Files"** 按钮
2. **选择文件**:
   ```
   D:\桌面\富勒抓包项目\extracted_classes\sh\cn\com\flux\client\server\HttpClientManager.class
   ```
3. **点击 "Upload & Decompile"** 按钮

---

### 步骤 3: 查看结果

等待几秒钟，右侧会显示反编译后的 Java 源码：

```java
// 示例输出格式
package sh.cn.com.flux.client.server;

public class HttpClientManager {
    // 字段
    private String databaseConfigProperties;
    private HashMap connMap;
    
    // ⭐ 重点找这个函数！
    private String generateRCTS004(...) {
        // ... 加密逻辑在这里
    }
    
    // 其他方法
    public void sendRequest() {
        // ...
    }
}
```

---

### 步骤 4: 保存代码

1. **全选** (Ctrl+A)
2. **复制** (Ctrl+C)
3. **粘贴到记事本**
4. **保存为** `HttpClientManager.txt`
5. **发送给我分析**

---

### 步骤 5: 重复操作

对以下文件也执行相同操作：

| 文件名 | 优先级 | 说明 |
|--------|--------|------|
| `HttpClientManager.class` | ⭐⭐⭐ | 最重要，包含完整逻辑 |
| `RCHCValue.class` | ⭐⭐⭐ | 包含 RCTS 常量数组 |
| `HttpClientManager2.class` | ⭐⭐ | 辅助类 |
| `AuthInfoManager.class` | ⭐ | 认证相关 |

---

## ✅ 方案 B: 下载 CFR 反编译器（离线，推荐）⭐⭐⭐

CFR 是目前最好的 Java 反编译器之一，支持 Java 8+。

### 下载

**官网**: https://www.benf.org/other/cfr/

**直接下载**: 
```
https://www.benf.org/other/cfr/cfr_0.152.jar
```

---

### 使用方法

1. **创建批处理文件** (`decompile.bat`):

```batch
@echo off
set CFR_PATH=D:\Downloads\cfr_0.152.jar
set CLASS_FILE=%1
set OUTPUT_DIR=%2

if "%CLASS_FILE%"=="" (
    echo Usage: decompile.bat ^<class file^> ^<output dir^>
    exit /b 1
)

java -jar %CFR_PATH% --outputdir %OUTPUT_DIR% %CLASS_FILE%
echo 反编译完成！
pause
```

2. **运行**:

```cmd
decompile.bat "D:\桌面\富勒抓包项目\extracted_classes\sh\cn\com\flux\client\server\HttpClientManager.class" "D:\桌面\富勒抓包项目\decompiled_output"
```

3. **查看结果**:
   - 打开 `D:\桌面\富勒抓包项目\decompiled_output`
   - 找到 `HttpClientManager.java`
   - 用记事本打开

---

## ✅ 方案 C: 下载 JD-GUI（图形界面）⭐⭐

### 下载

**官网**: http://java-decompiler.github.io/

**GitHub**: https://github.com/java-decompiler/jd-gui/releases

---

### 使用方法

1. **运行** `jd-gui.exe`
2. **File → Open File**
3. **选择** `HttpClientManager.class`
4. **直接查看**反编译代码
5. **File → Save All Sources** 保存所有源码

---

## 🔍 找到代码后找什么？

### 1. 在 HttpClientManager 中查找

**搜索关键词**:
- `RCTS`
- `generate`
- `encode`
- `6800`
- `-57, -108, -94`

**可能的代码模式**:

```java
// 模式 A: 固定数组
int[] rctsTemplate = new int[]{
    -57, -108, -94, -101, ..., 6798
};

// 模式 B: 校验和计算
int checksum = 6800 - days;
array[array.length - 1] = checksum;

// 模式 C: 日期编码
SimpleDateFormat sdf = new SimpleDateFormat("yyyy-MM-dd");
String dateStr = sdf.format(startDate);

// 模式 D: 字符串拼接
StringBuilder sb = new StringBuilder();
for (int value : values) {
    sb.append(value).append(",");
}
String rcts004 = URLEncoder.encode(sb.toString(), "UTF-8");
```

---

### 2. 在 RCHCValue 中查找

**可能的内容**:

```java
public class RCHCValue {
    // ⭐ 这是我们要找的！
    public static final String RCTS001 = "-77,-76,-74,152";
    public static final String RCTS004 = "...";  // 模板
    
    // 或者
    public static final int[] RCTS_TEMPLATE = {
        -57, -108, -94, ...
    };
    
    public static final int CHECKSUM_BASE = 6800;
}
```

---

## 📋 操作检查清单

完成后打勾：

### 使用在线工具
- [ ] 访问 https://www.decompiler.com/
- [ ] 上传 `HttpClientManager.class`
- [ ] 获得 Java 源码
- [ ] 复制并保存为 `HttpClientManager.txt`
- [ ] 上传 `RCHCValue.class`
- [ ] 获得 Java 源码
- [ ] 复制并保存为 `RCHCValue.txt`
- [ ] 把两个文件发给我

### 使用 CFR（离线）
- [ ] 下载 `cfr_0.152.jar`
- [ ] 创建 `decompile.bat`
- [ ] 运行批处理反编译 `HttpClientManager.class`
- [ ] 查看输出的 `.java` 文件
- [ ] 发送给我也行

---

## 💡 如果代码被混淆

如果看到的代码是这样的：

```java
public class a {
    private String b;
    private HashMap c;
    
    public String a(String paramString) {
        // 一堆乱码逻辑
    }
}
```

**不要慌！**

1. **截图发给我** - 我能分析
2. **找字符串常量** - 即使混淆，字符串也不会变
3. **找数字数组** - `{-57, -108, ...}` 这种很明显

---

## 🎯 预期成果

成功反编译后，你将得到类似这样的代码：

```java
// HttpClientManager.java (片段)

private String buildRCTS004(Map<String, Object> conditions) {
    // 1. 获取基础模板
    int[] template = RCHCValue.RCTS_TEMPLATE.clone();
    
    // 2. 根据条件修改特定位置
    Date startDate = (Date)conditions.get("startDate");
    Date endDate = (Date)conditions.get("endDate");
    long days = (endDate.getTime() - startDate.getTime()) / (24 * 60 * 60 * 1000) + 1;
    
    // 3. 编码日期信息
    String dateStr = dateFormat.format(startDate);
    byte[] dateBytes = dateStr.getBytes("UTF-8");
    
    // 4. 写入到模板的特定位置（比如 351-393）
    for (int i = 0; i < dateBytes.length; i++) {
        template[351 + i] = dateBytes[i];
    }
    
    // 5. 计算校验和
    template[template.length - 1] = 6800 - (int)days;
    
    // 6. 转为字符串并 URL 编码
    StringBuilder sb = new StringBuilder();
    for (int i = 0; i < template.length; i++) {
        sb.append(template[i]);
        if (i < template.length - 1) sb.append(",");
    }
    
    return URLEncoder.encode(sb.toString(), "UTF-8");
}
```

一旦找到这个函数，我就能用 Python 重写它！

---

## 📞 现在行动

**请选择你要用的方法**:

### A. 在线工具（最快，推荐）
→ 我现在就打开浏览器上传文件

### B. CFR 离线反编译（最专业）
→ 我去下载 CFR

### C. JD-GUI 图形界面
→ 我去下载 JD-GUI

### D. 你帮我用其他方法
→ 告诉我还有什么办法

**选好后立即开始操作，有问题随时问我！**
