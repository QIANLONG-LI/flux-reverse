# 如何从 Wireshark 提取真实 SQL

## 方法 1: 查看之前的抓包记录

1. **打开 Wireshark**
2. **找到成功的查询请求**
   - 过滤条件：`http.request.method == "POST"`
   - 查找 URL: `/fluxWmsV3Serv/sqlquery.do`

3. **查看 RCTS004 参数**
   - 在 HTTP Headers 中找到 `RCTS004`
   - 或者在 POST body 中找 `RCTS004=xxx`

4. **解码 RCTS004**
   ```bash
   # RCTS004 是 URL 编码的，需要解码
   # 例如：-57%2C-108 → -57,-108
   
   # 使用在线工具：https://www.urlencoder.org/
   # 或使用 Python:
   python -c "import urllib.parse; print(urllib.parse.unquote('你的 RCTS004 值'))"
   ```

5. **复制解码后的 SQL**
   - 这就是真实可用的 SQL！

---

## 方法 2: 使用 Java 客户端执行一次查询

1. **打开 fluxWMS Java 客户端**
2. **执行一个简单的查询**（比如库存查询、用户查询）
3. **同时用 Wireshark 抓包**
4. **从抓包中提取 RCTS004**

---

## 方法 3: 直接告诉我您要查询什么

如果您知道数据库中有啥表，可以直接告诉我：

**示例**:
```
"帮我查询 t_user 表的前 10 条记录"
"查询 t_inventory 表的库存数据"
"查询所有仓库信息"
```

我会帮您构造正确的 SQL！

---

## 快速验证方法

拿到 SQL 后，我们会：

1. **用 Python 脚本执行这个 SQL**
2. **如果成功** → 完成！✅
3. **如果失败** → 调整 SQL 语法

---

## 常见数据库的 SQL 语法

### SQL Server
```sql
SELECT TOP 10 * FROM 表名
```

### Oracle
```sql
SELECT * FROM 表名 WHERE ROWNUM <= 10
```

### MySQL
```sql
SELECT * FROM 表名 LIMIT 10
```

### PostgreSQL
```sql
SELECT * FROM 表名 LIMIT 10
```

---

## 您现在可以...

**选择 1**: 从 Wireshark 抓包中提取 RCTS004，然后告诉我内容

**选择 2**: 直接告诉我："查询 XXX 表的前 10 条数据"

**选择 3**: 提供您知道的任何表名

**选择 4**: 如果您有 Java 客户端的操作录屏或截图，也可以发给我
