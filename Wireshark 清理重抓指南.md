# Wireshark 清理和重新抓包指南

## 🧹 方法一：清空当前抓包（推荐）⭐

### 快捷键方式（最快）

**按 `Ctrl + Shift + E`**
- 立即清空所有已抓的数据包
- 保持抓包状态（继续抓包）
- 过滤器设置保留

### 菜单方式

1. **编辑 (Edit)** → **清空捕获列表 (Clear Capture List)**
2. 或：**捕获 (Capture)** → **清空 (Clear)**

---

## 🛑 方法二：停止后重新开始

### 步骤：

1. **停止当前抓包**
   - 按 `Ctrl + Shift + E` 清空
   - 或点击红色停止按钮 ⏹️

2. **清空抓包数据**
   - 如果第 1 步已清空，跳过此步
   - 否则：菜单 → Edit → Clear Capture List

3. **设置过滤器**（重要！）
   ```
   ip.addr == 117.122.214.6
   ```
   在顶部的过滤框中输入

4. **重新开始抓包**
   - 按 `Ctrl + Shift + R` 重新开始
   - 或点击蓝色开始按钮 ▶️

---

## ⚡ 方法三：使用工具栏按钮

### 工具栏位置（顶部）

```
[▶️ 开始] [⏹️ 停止] [🔄 重启] [🗑️ 清空]
```

### 操作顺序：

1. 点击 **🗑️ 清空** 按钮
2. 确认过滤器已设置：`ip.addr == 117.122.214.6`
3. 点击 **▶️ 开始** 按钮

---

## 🎯 推荐的完整流程

### 针对 fluxWMS 抓包：

**步骤 1：准备工作**
```
✓ 确保 fluxWMS 程序已启动
✓ 确保 Wireshark 已选择正确的网卡
```

**步骤 2：清空旧数据**
```
按 Ctrl + Shift + E 清空所有包
```

**步骤 3：设置过滤器**
```
在过滤框输入：ip.addr == 117.122.214.6
按 Enter 确认
```

**步骤 4：开始抓包**
```
按 Ctrl + Shift + R 开始抓包
或点击 ▶️ 按钮
```

**步骤 5：执行操作**
```
在 fluxWMS 中：
- 点击查询按钮
- 或执行其他你想抓取的操作
```

**步骤 6：观察流量**
```
看到有数据包出现时：
- 说明抓到了目标流量
- 按 Ctrl + Shift + E 停止抓包
```

**步骤 7：复制数据**
```
1. 找到 POST 请求的数据包
2. 右键 → Follow → HTTP Stream
3. 复制完整的 POST 数据
```

---

## 💡 实用技巧

### 技巧 1：快速定位 fluxWMS 进程

**PowerShell 命令：**
```powershell
Get-Process | Where-Object {$_.ProcessName -like "*fluxWMS*"}
```

记下 PID（进程 ID），然后在 Wireshark 中过滤：
```
ip.addr == 117.122.214.6 and tcp.port == 18686
```

---

### 技巧 2：使用显示过滤器

**常用过滤器：**

```wireshark
# 只看 HTTP POST 请求
http.request.method == "POST"

# 只看特定 URL
http.request.uri contains "sqlquery.do"

# 只看 fluxWMS 服务器
ip.addr == 117.122.214.6

# 组合过滤（推荐）
ip.addr == 117.122.214.6 && http.request.method == "POST"
```

---

### 技巧 3：快速找到最新请求

**方法：**
1. 点击 **Time** 列标题（按时间排序）
2. 滚动到最底部（最新的包）
3. 找 **POST** 方法的请求

**或使用搜索：**
```
按 Ctrl + F
选择 "Packet Details"
输入：POST /fluxWmsV3Serv/sqlquery.do
```

---

## 📋 详细操作步骤（图文说明）

### 第一步：清空旧包

```
Wireshark 界面：
┌─────────────────────────────────────┐
│ File Edit View Go Capture ...      │ ← 菜单栏
├─────────────────────────────────────┤
│ [▶️] [⏹️] [🗑️] [🔍]               │ ← 工具栏
├─────────────────────────────────────┤
│ Filter: ip.addr == 117.122.214.6   │ ← 过滤框
├─────────────────────────────────────┤
│ No. | Time     | Source | Dest ... │ ← 数据包列表
│  1  | 0.000000 | ...    | ...      │
│  2  | 0.123456 | ...    | ...      │
│ ... │          │        │          │
└─────────────────────────────────────┘

操作：
1. 按 Ctrl + Shift + E
   或
2. 点击工具栏的 🗑️ 按钮
```

### 第二步：确认过滤器

```
Filter: ip.addr == 117.122.214.6
         ↑ 确保这里已经设置好
```

如果没设置，手动输入并按 Enter。

### 第三步：开始抓包

```
点击 ▶️ 按钮
或
按 Ctrl + Shift + R
```

### 第四步：在 fluxWMS 中操作

```
打开 fluxWMS 程序
→ 登录（如果需要）
→ 点击"查询"按钮
→ 或执行其他操作
```

### 第五步：观察 Wireshark

```
当看到新的数据包出现：
  No. | Time     | Source        | Dest
  1   | 0.000000 | 192.168.x.x   | 117.122.214.6  ← 这是请求
  2   | 0.123456 | 117.122.214.6 | 192.168.x.x    ← 这是响应
```

### 第六步：停止并分析

```
按 ⏹️ 停止按钮
或
继续抓包，直接查找数据包
```

### 第七步：找到 POST 请求

**方法 A：浏览查找**
```
在数据包列表中找：
- Info 列包含 "POST"
- Destination 是 117.122.214.6
```

**方法 B：使用过滤器**
```
在过滤框输入：
http.request.method == "POST"

这样只显示 POST 请求
```

### 第八步：查看完整数据

```
1. 双击 POST 请求的数据包
   或
2. 右键 → Follow → HTTP Stream
```

会弹出一个新窗口显示完整的 HTTP 对话。

### 第九步：复制 POST 数据

```
在弹出的窗口中：

POST /fluxWmsV3Serv/sqlquery.do?reqvar=sqlQueryV1 HTTP/1.1
Host: wms.toread.com.cn:18686
Content-Type: application/x-www-form-urlencoded

RCTS001=-77,-76,-74,152
RCTS004=-57%2C-108%2C...
TORCS001=MzQzODJjMzUzMDJj...
TORCS002=1775223216579
TORCS003=a024ea25c50e929c480c8fc6c4b32b4f
...

选中从 RCTS 开头的所有参数
按 Ctrl + C 复制
```

---

## 🎬 快速操作视频脚本

如果你想要最快的操作流程：

```
1. 按 Ctrl + Shift + E     (清空旧包)
2. 输入过滤器并回车        (ip.addr == 117.122.214.6)
3. 按 Ctrl + Shift + R     (开始抓包)
4. 在 fluxWMS 中点查询     (触发网络请求)
5. 看到数据包后按 ⏹️       (停止抓包)
6. 找 POST 请求            (Info 列显示 POST)
7. 右键 → Follow → HTTP Stream
8. 复制 POST 数据          (Ctrl + C)
9. 粘贴给我                (Ctrl + V)
```

全程约 30 秒！

---

## ⚠️ 常见问题

### Q1: 清空后还是看到旧的包？
**A:** 确保你按的是 `Ctrl + Shift + E`，不是 `Ctrl + E`

### Q2: 找不到 POST 请求？
**A:** 使用过滤器：`http.request.method == "POST"`

### Q3: 抓了很多包但都不是？
**A:** 
- 检查过滤器是否正确
- 确认 fluxWMS 程序确实在联网
- 用 netstat 确认连接地址

### Q4: 看不到 POST 数据内容？
**A:** 
- 双击数据包展开详情
- 或右键 → Follow → HTTP Stream

---

## 🔍 验证是否成功

成功的标志：

✅ 看到了 POST 请求  
✅ 目标地址是 `117.122.214.6:18686`  
✅ URL 包含 `/fluxWmsV3Serv/sqlquery.do`  
✅ POST 数据包含 `RCTS` 和 `TORCS` 参数  

如果都满足，恭喜你已经成功抓包！

---

**下一步：** 把复制的参数发给我，我帮你更新到脚本中！🚀
