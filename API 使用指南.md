# fluxWMS API 自动化查询工具 - 使用指南

## 📋 功能特性

### 基础版本 (fluxwms_api_client.py)
- ✅ 自动生成 TORCS001/002/003 加密参数
- ✅ 自动解析响应数据
- ✅ 导出 CSV 和 JSON 格式
- ✅ 支持重试机制
- ✅ 详细日志记录

### 高级版本 (fluxwms_advanced.py)
- ✅ 所有基础版功能
- ✅ 数据去重 (增量下载)
- ✅ 定时自动查询
- ✅ 自定义输出目录
- ✅ 下载历史记录
- ✅ 命令行参数支持

---

## 🚀 快速开始

### 方法 1: 双击运行 (推荐)

直接双击 **`运行爬虫.bat`** 即可自动执行查询并下载数据。

### 方法 2: 命令行运行

```bash
# 基本查询
python fluxwms_api_client.py

# 高级查询 (单次)
python fluxwms_advanced.py

# 定时查询 (每 30 分钟)
python fluxwms_advanced.py --interval 1800

# 自定义输出目录
python fluxwms_advanced.py --output-dir "D:\导出数据"

# 同时保存 JSON
python fluxwms_advanced.py --json

# 定时查询 10 次后停止
python fluxwms_advanced.py --interval 1800 --max-runs 10
```

---

## 📁 文件说明

```
富勒抓包项目/
├── config.json                  # 配置文件 (必须)
├── fluxwms_api_client.py        # 基础客户端
├── fluxwms_advanced.py          # 高级客户端 (带定时/去重)
├── 运行爬虫.bat                 # 一键运行脚本
├── output/                      # 输出目录 (自动创建)
│   ├── fluxwms_20260403_143025.csv
│   ├── fluxwms_20260403_143025.json
│   └── download_history.json    # 下载历史 (用于去重)
└── fluxwms_api.log              # 运行日志
```

---

## ⚙️ 配置文件说明

### config.json 结构

```json
{
  "server": {
    "url": "http://wms.toread.com.cn:18686/fluxWmsV3Serv/sqlquery.do?reqvar=sqlQueryV1",
    "host": "wms.toread.com.cn:18686"
  },
  "cookies": {
    "JSESSIONID": "你的 SESSIONID"
  },
  "headers": {
    "User-Agent": "Jakarta Commons-HttpClient/3.1",
    "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8"
  },
  "fixed_params": {
    "RCTS001": "-77,-76,-74,152",
    "RCTS005": "-103,78",
    // ... 其他固定参数
  },
  "user_info": {
    "user_id": "020029"
  }
}
```

### 需要更新的参数

| 参数 | 位置 | 获取方式 | 更新频率 |
|------|------|----------|----------|
| **JSESSIONID** | cookies | Wireshark 抓包 | 会话过期时 |
| **RCTS004** | fixed_params | Wireshark 复制最新值 | 每次查询前 |
| **TORCS001** | dynamic_params | 自动生成 (无需手动更新) | - |
| **TORCS002** | dynamic_params | 自动生成 (当前时间戳) | - |
| **TORCS003** | dynamic_params | 自动生成 (MD5 签名) | - |

⚠️ **重要提示**: 
- RCTS004 具有时效性，必须在 fluxWMS 客户端查询后立即从 Wireshark 复制最新值
- JSESSIONID 过期时会导致 401 错误，需要重新抓包更新

---

## 🔧 高级用法

### 1. 修改查询条件

在 fluxWMS 客户端软件中执行你想要的查询操作，同时用 Wireshark 抓包，然后：

1. 找到 `POST /fluxWmsV3Serv/sqlquery.do` 请求
2. 复制请求体中的 `RCTS004` 参数值
3. 粘贴到 `config.json` 的 `fixed_params.RCTS004` 字段

### 2. 定时查询配置

```bash
# 每 5 分钟查询一次
python fluxwms_advanced.py --interval 300

# 每 1 小时查询一次
python fluxwms_advanced.py --interval 3600

# 每 30 分钟查询一次，最多运行 10 次
python fluxwms_advanced.py --interval 1800 --max-runs 10
```

### 3. 数据去重

高级版本默认启用去重功能，基于第一条记录的主键判断。

```bash
# 禁用去重
python fluxwms_advanced.py --no-dedup

# 查看下载历史
cat output/download_history.json
```

### 4. 自定义输出

```bash
# 指定输出目录
python fluxwms_advanced.py --output-dir "D:\WMS 数据"

# 只保存 JSON，不保存 CSV
python fluxwms_advanced.py --no-csv --json

# 不显示预览 (静默模式)
python fluxwms_advanced.py --no-preview
```

---

## 📊 输出文件格式

### CSV 格式示例

```csv
DF01,DF02,DF03,DF04,DF05,DF06,O_MAINKEY
020029,020029,2026-04-03 10,2026-04-03 10,40,40,1
021002,021002,2026-04-02 09,2026-04-02 09,48,48,2
```

### JSON 格式示例

```json
{
  "success": true,
  "message": "Get Record Successfully. Return 100 Records.",
  "row_count": 100,
  "columns": ["DF01", "DF02", "DF03", "DF04", "DF05", "DF06", "O_MAINKEY"],
  "data": [
    {
      "DF01": "020029",
      "DF02": "020029",
      "DF03": "2026-04-03 10",
      "DF04": "2026-04-03 10",
      "DF05": "40",
      "DF06": "40",
      "O_MAINKEY": "1"
    }
  ]
}
```

---

## 🐛 故障排查

### 问题 1: HTTP 500 错误

**原因**: RCTS004 参数过期或无效

**解决**:
1. 打开 fluxWMS 客户端重新查询
2. 用 Wireshark 抓取最新的 RCTS004
3. 更新 config.json 中的 RCTS004 值

### 问题 2: HTTP 401 错误

**原因**: JSESSIONID 过期

**解决**:
1. 重新登录 fluxWMS 客户端
2. 用 Wireshark 抓取新的 JSESSIONID
3. 更新 config.json 中的 cookies.JSESSIONID

### 问题 3: 返回 0 条记录

**原因**: 查询条件无匹配数据

**解决**:
- 检查 fluxWMS 客户端的查询条件
- 确认数据库中有符合条件的数据

### 问题 4: 连接超时

**原因**: 网络问题或服务器不可达

**解决**:
- 检查网络连接
- 确认服务器地址和端口正确
- 联系管理员确认服务状态

---

## 📝 日志查看

运行日志保存在 `fluxwms_api.log`,包含详细的请求和响应信息。

```bash
# Windows 查看日志
type fluxwms_api.log

# PowerShell 实时查看
Get-Content fluxwms_api.log -Wait -Tail 50
```

---

## 🔐 加密算法说明

### TORCS001 (用户标识)

```
原始字符串 → ASCII 码十进制 → 十六进制 → Base64
格式：{user_id}_____{timestamp}
```

### TORCS002 (时间戳)

直接使用当前毫秒时间戳

### TORCS003 (MD5 签名)

可能的算法:
- MD5(timestamp + user_id)
- MD5(user_id + timestamp)
- MD5(timestamp)

目前默认使用第一种，可在代码中修改测试。

### RCTS 参数

加密的查询条件，需要从抓包获取。具体加密算法需要反编译 fluxWMS.exe。

---

## 💡 最佳实践

1. **首次使用**:
   - 先用 Wireshark 抓取完整的登录和查询过程
   - 复制所有必要参数到 config.json
   - 运行基础版本测试

2. **日常使用**:
   - 使用高级版本的定时查询功能
   - 启用数据去重避免重复下载
   - 设置合适的输出目录便于管理

3. **参数更新**:
   - 每次在 fluxWMS 改变查询条件后，立即更新 RCTS004
   - 遇到 401 错误时更新 JSESSIONID
   - 定期清理 download_history.json 释放空间

4. **数据处理**:
   - CSV 适合用 Excel 打开分析
   - JSON 适合程序化处理
   - 建议同时保存两种格式

---

## 📞 技术支持

如有问题，请提供:
1. fluxwms_api.log 日志文件
2. 使用的命令参数
3. 错误截图或报错信息

---

## 🔄 更新日志

### v1.0 (2026-04-03)
- ✅ 实现基础 API 查询功能
- ✅ 支持 CSV/JSON 导出
- ✅ 自动加密参数生成
- ✅ 定时查询
- ✅ 数据去重
- ✅ 命令行参数支持
- ✅ 详细日志记录
