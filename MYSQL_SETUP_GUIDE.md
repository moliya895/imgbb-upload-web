# MySQL 数据库配置指南

本指南将帮助您配置 ImgBB 相册管理器以使用 MySQL 数据库。

## 📋 前提条件

1. **安装 MySQL 服务器**（如果尚未安装）
2. **安装 Python MySQL 驱动**：
   ```bash
   pip install pymysql
   ```

## 🔧 配置步骤

### 1. 创建 MySQL 数据库

登录 MySQL 并创建数据库：

```sql
CREATE DATABASE imgbb_albums CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 2. 创建 MySQL 用户（可选）

为应用创建专用用户：

```sql
CREATE USER 'imgbb_user'@'localhost' IDENTIFIED BY '你的密码';
GRANT ALL PRIVILEGES ON imgbb_albums.* TO 'imgbb_user'@'localhost';
FLUSH PRIVILEGES;
```

### 3. 配置环境变量

在 `.env` 文件中添加 MySQL 配置：

```env
# ImgBB API 配置
IMGBB_API_KEY=你的ImgBB_API密钥

# 数据库配置
DB_TYPE=mysql          # 数据库类型：sqlite 或 mysql
DB_HOST=localhost      # MySQL 主机地址
DB_PORT=3306          # MySQL 端口
DB_NAME=imgbb_albums  # 数据库名称
DB_USER=imgbb_user    # MySQL 用户名
DB_PASSWORD=你的密码   # MySQL 密码
```

### 4. 初始化数据库表

运行以下命令初始化数据库表结构：

```bash
python -c "from album_manager import AlbumManager; AlbumManager.from_env().initialize_database()"
```

或者使用 CLI 命令：

```bash
python cli.py init-db
```

## 📊 数据库表结构

### albums 表（相册表）

```sql
CREATE TABLE albums (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_albums_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

### images 表（图片表）

```sql
CREATE TABLE images (
    id INT AUTO_INCREMENT PRIMARY KEY,
    album_id INT NOT NULL,
    file_name VARCHAR(500) NOT NULL,
    file_path VARCHAR(1000) NOT NULL UNIQUE,
    url VARCHAR(500) NOT NULL,
    display_url VARCHAR(500) NOT NULL,
    delete_url VARCHAR(500) NOT NULL,
    size BIGINT NOT NULL,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (album_id) REFERENCES albums(id) ON DELETE CASCADE,
    INDEX idx_images_album_id (album_id),
    INDEX idx_images_file_path (file_path),
    INDEX idx_images_file_name (file_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

## 🚀 使用方法

配置完成后，所有命令的使用方式与 SQLite 版本完全相同：

### 上传文件夹并保存到 MySQL：

```bash
python cli.py upload-folder "你的文件夹路径" --enable-db
```

### 查看相册列表：

```bash
python cli.py list-albums
```

### 生成 HTML 相册：

```bash
python cli.py generate-html
```

## 🔄 从 SQLite 迁移到 MySQL

如果您已经在使用 SQLite，可以使用以下脚本迁移数据：

```bash
python migrate_to_mysql.py
```

## ⚙️ 高级配置

### 连接池配置

在 `.env` 文件中添加连接池配置：

```env
DB_POOL_SIZE=5          # 连接池大小
DB_MAX_OVERFLOW=10      # 最大溢出连接数
DB_POOL_TIMEOUT=30      # 连接超时时间（秒）
```

### SSL 连接

如果需要使用 SSL 连接 MySQL：

```env
DB_SSL_CA=/path/to/ca.pem
DB_SSL_CERT=/path/to/client-cert.pem
DB_SSL_KEY=/path/to/client-key.pem
```

## 🐛 故障排除

### 连接失败

1. 检查 MySQL 服务是否运行：
   ```bash
   systemctl status mysql  # Linux
   # 或
   net start MySQL  # Windows
   ```

2. 检查防火墙设置是否允许 3306 端口

3. 验证用户权限：
   ```sql
   SHOW GRANTS FOR 'imgbb_user'@'localhost';
   ```

### 字符编码问题

确保数据库和表都使用 `utf8mb4` 字符集：

```sql
ALTER DATABASE imgbb_albums CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
ALTER TABLE albums CONVERT TO CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
ALTER TABLE images CONVERT TO CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 性能优化

1. **添加索引**（已在表结构中包含）
2. **调整 MySQL 配置**（`my.cnf` 或 `my.ini`）：
   ```ini
   [mysqld]
   innodb_buffer_pool_size = 256M
   max_connections = 100
   ```

## 📝 注意事项

1. **备份数据**：定期备份 MySQL 数据库
   ```bash
   mysqldump -u imgbb_user -p imgbb_albums > backup.sql
   ```

2. **安全性**：
   - 不要在代码中硬编码密码
   - 使用强密码
   - 限制数据库用户权限

3. **性能**：
   - MySQL 适合多用户并发访问
   - 对于单用户场景，SQLite 可能更简单

## 🔗 相关资源

- [MySQL 官方文档](https://dev.mysql.com/doc/)
- [PyMySQL 文档](https://pymysql.readthedocs.io/)
- [SQLAlchemy 文档](https://docs.sqlalchemy.org/)（如果使用 ORM）
