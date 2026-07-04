# 🚀 直接 API 调用模式使用指南

## 🎯 功能说明

**直接模式**可以直接调用 API 接口，**完全不需要打开 fluxWMS 程序**！

---

## 📋 使用步骤

### 首次使用（需要先获取参数）

**第 1 次使用时**，需要先通过 fluxWMS 程序获取一次参数：

1. **打开 fluxWMS 程序**并登录
2. **运行手动模式**：
   ```bash
   python auto_spider.py
   ```
3. **在 fluxWMS 中点击【查询】按钮**
4. 脚本会自动**捕获参数并保存**到 `config.json`
5. 之后就可以**直接运行**了！

---

### 之后使用（直接调用 API）

**参数保存后**，就可以直接运行了：

```bash
python auto_spider.py direct
```

或者输入：
```bash
python auto_spider.py
```
然后选择 `3`（直接模式）

**完全不需要打开 fluxWMS 程序！**

---

## 🎯 工作原理

```
读取 config.json → 使用缓存的参数 → 直接调用 API → 下载数据 → 保存 CSV
```

脚本会使用：
- ✅ 缓存的 RCTS004（加密参数）
- ✅ 缓存的 TORCS001（用户信息）
- ✅ 动态生成 TORCS002（时间戳）
- ✅ 固定的其他参数

---

## 💡 常见问题

### Q1: HTTP 500 错误

**原因：** 缓存的参数过期了

**解决方法：**
1. 打开 fluxWMS 程序
2. 运行手动模式：`python auto_spider.py`
3. 在 fluxWMS 中点查询，更新参数
4. 之后又可以继续直接使用

### Q2: 参数有效期多久？

- **TORCS002**（时间戳）：每次都自动生成
- **TORCS001**（用户信息）：较稳定，可能几天不变
- **RCTS004**（加密参数）：**每次查询都不同**，但缓存的可以用一段时间

**建议：** 遇到 HTTP 500 就更新一次参数

### Q3: 能定时自动执行吗？

可以！使用定时模式：

```bash
# 每 30 分钟执行一次
python auto_spider.py schedule

# 每 15 分钟执行一次，最多执行 10 次
python auto_spider.py schedule 15 10
```

**注意：** 定时模式也需要先获取一次参数

---

## 📊 完整的 4 种模式

| 模式 | 命令 | 需要 fluxWMS | 说明 |
|------|------|-------------|------|
| **手动模式** | `python auto_spider.py` | ✅ 需要 | 首次使用，获取参数 |
| **自动模式** | `python auto_spider.py 2` | ✅ 需要 | 脚本自动点击查询 |
| **直接模式** | `python auto_spider.py direct` | ❌ 不需要 | 直接调用 API（推荐） |
| **定时模式** | `python auto_spider.py schedule` | ❌ 不需要 | 定时自动执行 |

---

## 🚀 推荐工作流程

### 首次使用
```bash
# 1. 打开 fluxWMS
# 2. 运行手动模式
python auto_spider.py
# 3. 在 fluxWMS 中点查询
# 4. 参数已保存
```

### 日常使用
```bash
# 直接模式（不需要打开 fluxWMS）
python auto_spider.py direct

# 或者定时模式
python auto_spider.py schedule 30
```

### 遇到 HTTP 500
```bash
# 1. 打开 fluxWMS
# 2. 更新参数
python auto_spider.py
# 3. 之后继续使用直接模式
```

---

## ⚠️ 注意事项

1. **首次使用必须打开 fluxWMS** 获取参数
2. **参数会过期**，遇到 HTTP 500 就更新
3. **直接模式最方便**，不需要打开 fluxWMS
4. **CSV 文件保存在当前目录**

---

## 🎉 完成！

现在你可以：

✅ **不打开 fluxWMS** 直接导出数据  
✅ **随时运行** `python auto_spider.py direct`  
✅ **定时执行** `python auto_spider.py schedule`  

**开始使用吧！** 🚀
