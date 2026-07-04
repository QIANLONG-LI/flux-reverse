# fluxWMS 数据爬虫解决方案

## 问题分析

从 Wireshark 抓包分析结果：

### 接口信息
- **URL**: `http://wms.toread.com.cn:18686/fluxWmsV3Serv/sqlquery.do?reqvar=sqlQueryV1`
- **方法**: POST
- **协议**: HTTP/1.1
- **User-Agent**: Jakarta Commons-HttpClient/3.1

### 关键参数
1. **TORCS001**: Base64 编码的用户信息
   - 示例：`MzQzODJjMzUzMDJjMzQzODJjMzQzODJjMzUzMDJjMzUzNzJjMzkzNTJj...`
   - 解码后：`34382c35302c34382c34382c35302c35372c39352c39352c39352c39352c39352c34392c35352c35352c35332c35302c35302c34392c35312c35322c35332c35302c35342c3531`

2. **TORCS002**: 时间戳（毫秒）
   - 示例：`1775221989530`

3. **TORCS003**: MD5 签名
   - 示例：`74ff824a96a564511cb515f829c22a84`

4. **RCTS001-RCTS020**: 加密的请求数据
   - 这些参数看起来是经过特殊加密的
   - 每次请求都会变化

### 响应格式
```
YESNO$FV$Y$FF$MESSAGETEXT$FV$Get Record Successfully. Return 100 Records.$FF$ROWCOUNT$FV$100$FF$...
```

分隔符：
- `$FF$` - 字段分隔符
- `$RR$` - 记录分隔符
- `$FV$` - 值标记

## fluxWMS API 自动化查询工具

## 🎯 项目简介

本项目实现了 fluxWms 系统的 **全自动 API 查询和数据下载**,无需打开 fluxWms 客户端，直接通过 HTTP 接口获取数据。

### 核心功能

- ✅ **自动生成加密参数** (TORCS001/002/003)
- ✅ **智能数据去重** (增量下载)
- ✅ **定时自动查询** (支持任意间隔)
- ✅ **多格式导出** (CSV/JSON)
- ✅ **详细日志记录**
- ✅ **一键运行** (批处理支持)

---

## 🚀 快速开始

### 步骤 1: 准备环境

```bash
# 确保已安装 Python 3.6+
python --version

# 安装依赖
pip install requests schedule
```

### 步骤 2: 获取必要参数

1. **打开 Wireshark 抓包**
   - 过滤器：`http.request.method == "POST" and http contains "fluxWms"`

2. **在 fluxWMS 客户端执行一次查询**

3. **从 Wireshark 复制参数**
   - JSESSIONID (从响应头 Set-Cookie)
   - RCTS004 (从请求体)

4. **更新 config.json**
   ```json
   {
     "cookies": {
       "JSESSIONID": "这里粘贴你的值"
     },
     "fixed_params": {
       "RCTS004": "这里粘贴你的值"
     }
   }
   ```

### 步骤 3: 运行

#### 方法 A: 双击运行 (推荐)

双击 **`运行爬虫_增强版.bat`**

#### 方法 B: 命令行

```bash
# 基本查询
python fluxwms_advanced.py

# 定时查询 (每 30 分钟)
python fluxwms_advanced.py --interval 1800

# 自定义输出目录
python fluxwms_advanced.py --output-dir "D:\WMS 数据"
```

### 步骤 4: 查看结果

查询结果保存在 `output/` 目录:
- `fluxwms_YYYYMMDD_HHMMSS.csv` - CSV 格式
- `fluxwms_YYYYMMDD_HHMMSS.json` - JSON 格式

---

## 📁 文件说明

```
富勒抓包项目/
├── config.json                  # 配置文件 (必须)
├── fluxwms_api_client.py        # 基础 API 客户端
├── fluxwms_advanced.py          # 高级客户端 (推荐)
├── test_api.py                  # 测试脚本
├── 运行爬虫_增强版.bat          # 一键运行
├── output/                      # 输出目录 (自动创建)
│   ├── fluxwms_*.csv           # CSV 数据
│   ├── fluxwms_*.json          # JSON 数据
│   └── download_history.json   # 下载历史
├── fluxwms_api.log             # 运行日志
├── README_解决方案.md           # 本文件
├── 快速开始.md                 # 5 分钟上手教程
├── API 使用指南.md              # 详细文档
└── 项目总结.md                 # 技术总结
```

---

## 🔧 常用命令

```bash
# 单次查询
python fluxwms_advanced.py

# 定时查询 (每 30 分钟)
python fluxwms_advanced.py --interval 1800

# 输出到指定目录
python fluxwms_advanced.py --output-dir "D:\导出数据"

# 同时保存 JSON
python fluxwms_advanced.py --json

# 静默模式 (不显示预览)
python fluxwms_advanced.py --no-preview

# 定时查询 10 次后停止
python fluxwms_advanced.py --interval 1800 --max-runs 10

# 禁用去重
python fluxwms_advanced.py --no-dedup
```

---

## 💡 核心原理

### 1. TORCS001 双重编码

```
原始字符串 → ASCII 码十进制 → 十六进制 → Base64

示例:
"020029_____1775224140451"
→ "48,50,48,48,50,57,95..."
→ "34382c35302c34382c..."
→ "MzQzODJjMzUzMDJj..."
```

### 2. 响应解析

fluxWMS 使用特殊分隔符:
- `$` - 基础分隔符
- `$FV$` - Field Value
- `$FF$` - Field Finish  
- `$RR$` - Record Row

### 3. 增量下载

通过历史记录实现智能去重:
```python
# 保存已下载的 ID，下次跳过重复记录
downloaded_ids = ["020029", "021002", ...]
```

---

## ⚙️ 配置说明

### config.json 关键参数

| 参数 | 位置 | 获取方式 | 更新频率 |
|------|------|----------|----------|
| **JSESSIONID** | cookies | Wireshark 响应头 | 会话过期时 |
| **RCTS004** | fixed_params | Wireshark 请求体 | 每次查询变化 |
| **user_id** | user_info | 固定值 | 无需更新 |

⚠️ **重要**: RCTS004 具有时效性，必须在 fluxWMS 查询后立即抓包获取!

---

## 📊 输出示例

### CSV 格式
```csv
DF01,DF02,DF03,DF04,O_MAINKEY
020029,020029,2026-04-03 10,40,1
021002,021002,2026-04-02 09,48,2
```

### JSON 格式
```json
{
  "success": true,
  "row_count": 100,
  "data": [
    {
      "DF01": "020029",
      "DF02": "020029",
      "DF03": "2026-04-03 10",
      "O_MAINKEY": "1"
    }
  ]
}
```

---

## 🐛 故障排查

### HTTP 500 错误

**原因**: RCTS004 参数过期

**解决**: 
1. 在 fluxWMS 重新查询
2. Wireshark 抓取最新 RCTS004
3. 更新 config.json

### HTTP 401 错误

**原因**: JSESSIONID 过期

**解决**:
1. 重新登录 fluxWMS
2. 抓取新的 JSESSIONID
3. 更新 config.json

### 返回 0 条记录

**原因**: 查询条件无匹配数据

**解决**: 检查 fluxWMS 中的查询条件

---

## 📚 文档索引

- 🚀 **新手入门**: [`快速开始.md`](快速开始.md)
- 🔧 **详细用法**: [`API 使用指南.md`](API 使用指南.md)
- 📝 **技术细节**: [`项目总结.md`](项目总结.md)
- 🔍 **测试验证**: `python test_api.py`

---

## 🔐 安全提示

⚠️ 本项目仅供学习交流使用

- 请妥善保管账号密码
- 不要泄露 JSESSIONID
- 合理使用查询频率
- 遵守相关规章制度

---

## 🎉 使用建议

### 首次使用

1. 阅读 [`快速开始.md`](快速开始.md)
2. 运行测试：`python test_api.py`
3. 单次查询：`python fluxwms_advanced.py`

### 日常使用

1. 启用定时模式：`python fluxwms_advanced.py --interval 1800`
2. 定期更新 RCTS004(改变查询条件时)
3. 定期检查 output 目录

### 高级用法

1. 修改源代码实现自定义逻辑
2. 结合 pandas 进行数据分析
3. 集成到其他系统

---

## 📞 技术支持

遇到问题时:

1. 查看日志：`fluxwms_api.log`
2. 运行测试：`python test_api.py`
3. 检查配置：`config.json`
4. 重新抓包更新参数

---

**祝你使用愉快!** 🎊

### 方案 1：使用 fluxWMS 程序 + 重新抓包（推荐）

**步骤：**

1. **启动 fluxWMS 程序**

2. **启动 Wireshark 抓包**
   ```
   过滤器：ip.addr == 117.122.214.6
   ```

3. **在 fluxWMS 中执行操作**
   - 登录
   - 查询数据
   - 执行任何你想获取数据的操作

4. **在 Wireshark 中找到新的请求**
   - 右键 → Follow → HTTP Stream
   - 复制完整的 POST 数据

5. **更新脚本中的参数**
   - 打开 `fluxwms_spider.py`
   - 找到 `generate_request_params()` 方法
   - 替换为新的参数值

6. **运行脚本**
   ```bash
   python fluxwms_spider.py
   ```

### 方案 2：反编译 fluxWMS 获取加密算法

**工具：**
- dnSpy (.NET 反编译工具)
- 下载地址：https://github.com/dnSpy/dnSpy/releases

**步骤：**

1. **用 dnSpy 打开 fluxWMS.exe**

2. **搜索关键词**
   - `HttpClient`
   - `WebRequest`
   - `sqlquery`
   - `TORCS`
   - `RCTS`

3. **找到加密方法**
   - 查看如何生成 TORCS001、TORCS002、TORCS003
   - 查看 RCTS 参数的加密算法

4. **用 Python 实现相同的加密逻辑**

5. **更新脚本**

### 方案 3：使用 HTTP 代理工具（如果程序支持）

**工具：**
- EchoMirage
- 或任何支持强制代理的工具

**步骤：**

1. 配置 EchoMirage 拦截 fluxWMS 的请求

2. 在 fluxWMS 中操作

3. EchoMirage 会显示完整的请求

4. 复制请求参数到脚本

## 已创建的脚本

### 1. fluxwms_spider.py
- **功能**：使用固定参数请求数据
- **适用场景**：参数刚抓包，还未过期
- **限制**：参数会过期，需要经常更新

### 2. fluxwms_spider_v2.py
- **功能**：支持账号密码登录
- **适用场景**：知道加密算法
- **限制**：需要反编译程序获取加密逻辑

## 快速开始

### 如果你有 fluxWMS 账号密码：

1. 打开 fluxWMS 程序
2. 登录并执行查询操作
3. 用 Wireshark 抓包
4. 复制新的请求参数
5. 运行脚本：
   ```bash
   python fluxwms_spider.py
   ```

### 如果你不知道账号密码：

需要先获取账号密码，或者：
1. 在 fluxWMS 程序中查看是否有保存的密码
2. 联系系统管理员获取
3. 反编译程序查找硬编码的凭证

## 数据解析示例

从抓包结果看，返回的数据结构：

```
记录 1:
  code1: 020029
  code2: 020029
  datetime1: 2026-04-03 10
  datetime2: 2026-04-03 10
  num1: 40
  num2: 40
  short_code1: 1
  short_code2: 1
  name1: KJ
  name2: KJ
  name3: KJWMS
  name4: KJWMS
  index: 1
```

这看起来像是仓库/库存数据：
- 020029 可能是仓库编码
- 2026-04-03 是日期
- 40 可能是数量
- KJ 可能是类型代码
- KJWMS 可能是系统名称

## 下一步行动

### 立即执行：

1. **重新抓包获取最新参数**
   - 启动 fluxWMS
   - 执行查询操作
   - 用 Wireshark 抓包
   - 复制新的 POST 参数

2. **更新脚本**
   - 替换 `generate_request_params()` 中的参数

3. **运行测试**
   ```bash
   python fluxwms_spider.py
   ```

### 长期方案：

1. **反编译程序**（如果需要长期稳定使用）
   - 用 dnSpy 分析加密算法
   - 实现 Python 版本的加密函数

2. **创建配置化的爬虫**
   - 将参数提取到配置文件
   - 支持动态生成签名

## 常见问题

### Q: 为什么返回 500 错误？
A: 因为 TORCS002（时间戳）和 TORCS003（签名）已过期，需要使用最新的时间戳重新生成。

### Q: 如何获取正确的加密参数？
A: 有两种方法：
   1. 使用 fluxWMS 程序实际操作一次，然后抓包
   2. 反编译程序，分析加密算法

### Q: RCTS 参数是什么意思？
A: 这些是加密的请求数据，可能包含：
   - 查询条件
   - SQL 语句
   - 过滤参数
   - 排序规则

### Q: 数据格式能解析吗？
A: 可以，脚本中已有 `parse_response()` 方法，可以解析 `$FF$` 和 `$RR$` 分隔的数据。

## 联系支持

如果需要进一步帮助：
1. 提供最新的抓包数据
2. 说明你想获取什么类型的数据
3. 提供 fluxWMS 程序的更多信息

---

**最后更新**: 2026-04-03
**版本**: v1.0
