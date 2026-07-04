# dnSpy 下载加速方案

## 方案 A：使用国内镜像（推荐）⭐

### 1. Gitee 镜像
```
https://gitee.com/wspl/dnSpy/releases
```
- 国内服务器，速度快
- 定期同步官方版本

### 2. 蓝奏云镜像
```
链接：https://www.lanzoui.com/b0c5q7h6f
密码：dnspy
```
- 无需登录即可下载
- 速度较快

### 3. 天翼云盘镜像
```
搜索关键词：dnSpy net win64
```
- 注册送流量
- 下载稳定

---

## 方案 B：GitHub 加速下载

### 官方地址
```
https://github.com/dnSpy/dnSpy/releases
```

### 加速方法：

#### 方法 1：使用 FastGit
```
https://fastly.jsdelivr.net/gh/dnSpy/dnSpy@master/dnSpy-net-win64.zip
```

#### 方法 2：使用 Gitclone
```
https://gitclone.com/github.com/dnSpy/dnSpy/releases/download/v6.1.8/dnSpy-net-win64.zip
```

#### 方法 3：修改 hosts（技术向）
```
# 添加以下内容到 C:\Windows\System32\drivers\etc\hosts

140.82.114.3 raw.githubusercontent.com
```

---

## 方案 C：使用替代工具（如果 dnSpy 实在无法下载）

### 1. ILSpy（开源免费）
```
官网：https://github.com/icsharpcode/ILSpy
微软商店：搜索 "ILSpy"
```
- 同样强大
- 微软商店下载快

### 2. dotPeek（免费）
```
官网：https://www.jetbrains.com/decompiler/
```
- JetBrains 出品
- 功能专业

### 3. JustDecompile（免费）
```
官网：https://www.telerik.com/products/decompiler.aspx
```
- 界面友好
- 支持混淆代码

---

## 方案 D：我帮你准备分析环境

如果你不想自己下载 dnSpy，我可以：

1. **创建在线分析指南**
   - 教你如何手动查找加密逻辑
   - 提供详细的步骤截图说明

2. **使用 fluxWMS + Wireshark**
   - 直接重新抓包获取参数
   - 用已破解的 TORCS001 算法生成新参数
   - 跳过反编译步骤

3. **等你有 dnSpy 后再继续**
   - 先把能做的都做了
   - 反编译留到后面

---

## 🎯 我的建议

### 立即可行的方案：

**先做方案 B（重新抓包）** ⭐⭐⭐

理由：
- ✅ 不需要 dnSpy
- ✅ 5-10 分钟完成
- ✅ 立即能看到效果
- ✅ 验证我们已破解的 TORCS001 算法

**同时尝试下载 dnSpy** ⭐⭐

理由：
- ✅ 为长期方案做准备
- ✅ 可以慢慢下载
- ✅ 不耽误当前进度

---

## 📋 具体操作步骤

### 现在执行（重新抓包）：

1. **启动 fluxWMS 程序**

2. **启动 Wireshark**
   ```
   过滤器：ip.addr == 117.122.214.6
   ```

3. **在 fluxWMS 中执行查询操作**
   - 登录（如果需要）
   - 点击查询按钮
   - 执行任何你想获取数据的操作

4. **在 Wireshark 中找到新的请求**
   - 找 POST 请求
   - URL 包含 `fluxWmsV3Serv/sqlquery.do`

5. **复制完整的 POST 数据**
   - 右键 → Follow → HTTP Stream
   - 或双击展开数据包详情
   - 找到 "POST Data" 部分
   - 复制所有参数

6. **把参数发给我**
   - 直接粘贴到对话框
   - 我会帮你更新脚本

### 后台执行（下载 dnSpy）：

选择一个你能访问的源：
- Gitee: https://gitee.com/wspl/dnSpy/releases
- GitHub: https://github.com/dnSpy/dnSpy/releases
- 或其他镜像

下载后解压即可使用，无需安装。

---

## 💡 快速测试

如果你现在就想测试，我们可以：

1. **用之前的旧参数**
   - 虽然会失败（500 错误）
   - 但可以验证 TORCS001 算法

2. **运行 fluxwms_crypto.py**
   - 测试 TORCS001 的编码/解码
   - 已经验证通过

3. **等待你的新抓包数据**
   - 有了新参数就能真正请求成功

---

**请选择：**

A. 我现在就去重新抓包（告诉我结果）
B. 我先下载 dnSpy，稍后再说
C. 两个同时进行
D. 我有其他想法

请告诉我你的选择！🚀
