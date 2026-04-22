# 数据库连接测试总结

## 测试结果

### ✅ SQLite 连接测试
- **状态**: 正常
- **版本**: SQLite 3.51.1
- **数据**: 1 个相册，68 张图片
- **文件**: `imgbb_albums.db` (114 KB)

### ✅ MySQL 连接测试
- **状态**: 正常
- **版本**: MySQL 8.0.42
- **主机**: localhost:3306
- **数据库**: imgbb_albums
- **数据**: 已迁移（1 个相册，68 张图片）

## 测试脚本

### 1. 测试数据库连接

```bash
# 测试当前配置的数据库
python test_mysql_connection.py

# 测试 MySQL（使用 .env.mysql 配置）
python test_mysql.py
```

### 2. 数据迁移

```bash
# 将 SQLite 数据迁移到 MySQL
python migrate_sqlite_to_mysql.py
```

## 配置文件

### SQLite 配置（当前使用）

`.env` 文件：
```env
DB_TYPE=sqlite
DB_PATH=imgbb_albums.db
```

### MySQL 配置

`.env.mysql` 文件：
```env
DB_TYPE=mysql
DB_HOST=localhost
DB_PORT=3306
DB_NAME=imgbb_albums
DB_USER=root
DB_PASSWORD=ruoyi123
```

## 切换数据库

### 方式 1：修改 .env 文件

**使用 SQLite（推荐，简单）：**
```env
DB_TYPE=sqlite
DB_PATH=imgbb_albums.db
```

**使用 MySQL：**
```env
DB_TYPE=mysql
DB_HOST=localhost
DB_PORT=3306
DB_NAME=imgbb_albums
DB_USER=root
DB_PASSWORD=ruoyi123
```

### 方式 2：使用 DATABASE_URL

**SQLite：**
```env
DATABASE_URL=sqlite:///imgbb_albums.db
```

**MySQL：**
```env
DATABASE_URL=mysql+pymysql://root:ruoyi123@localhost:3306/imgbb_albums?charset=utf8mb4
```

## 验证配置

```bash
# 查看相册列表
python cli.py list-albums

# 查看统计信息
python cli.py stats

# 生成 HTML
python generate_enhanced_gallery.py
```

## 性能对比

| 指标 | SQLite | MySQL |
|------|--------|-------|
| 连接速度 | 极快 | 快 |
| 并发支持 | 低 | 高 |
| 数据量 | 适合小型 | 适合大型 |
| 部署复杂度 | 简单 | 中等 |
| 备份 | 复制文件 | 导出 SQL |

## 建议

### 个人使用 → SQLite ✅
- 无需安装数据库服务
- 配置简单
- 性能足够
- 易于备份（复制文件）

### 团队使用 → MySQL ✅
- 支持多用户并发
- 更好的数据完整性
- 支持远程访问
- 更强的查询性能

## 故障排除

### MySQL 连接失败

**错误**: `Access denied for user 'root'@'localhost'`

**解决方案**:
1. 检查密码是否正确
2. 检查 MySQL 服务是否运行
3. 检查用户权限

```sql
-- 创建用户并授权
CREATE USER 'imgbb_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON imgbb_albums.* TO 'imgbb_user'@'localhost';
FLUSH PRIVILEGES;
```

### 数据库不存在

**错误**: `Unknown database 'imgbb_albums'`

**解决方案**:
```sql
-- 创建数据库
CREATE DATABASE imgbb_albums CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 缺少 pymysql

**错误**: `No module named 'pymysql'`

**解决方案**:
```bash
pip install pymysql
```

## 测试文件清单

- `test_mysql_connection.py` - 通用数据库连接测试
- `test_mysql.py` - MySQL 专用测试（使用 .env.mysql）
- `migrate_sqlite_to_mysql.py` - 数据迁移工具
- `.env.mysql` - MySQL 配置模板

## 总结

✅ **SQLite 和 MySQL 都已测试通过**

- 当前使用 SQLite（简单、够用）
- MySQL 已配置并迁移数据（可随时切换）
- 提供了完整的测试和迁移工具

根据需求选择合适的数据库即可！
