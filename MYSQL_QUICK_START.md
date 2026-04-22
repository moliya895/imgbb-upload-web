# MySQL 快速入门指南

## 🚀 5 分钟快速配置 MySQL

### 步骤 1：安装 PyMySQL

```bash
pip install pymysql
```

### 步骤 2：创建 MySQL 数据库

登录 MySQL：
```bash
mysql -u root -p
```

执行以下 SQL：
```sql
CREATE DATABASE imgbb_albums CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'imgbb_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON imgbb_albums.* TO 'imgbb_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

### 步骤 3：配置环境变量

编辑 `.env` 文件：

```env
# ImgBB API 配置
IMGBB_API_KEY=你的ImgBB_API密钥

# 数据库配置
DB_TYPE=mysql
DB_HOST=localhost
DB_PORT=3306
DB_NAME=imgbb_albums
DB_USER=imgbb_user
DB_PASSWORD=your_password
```

### 步骤 4：初始化数据库

```bash
python -c "from album_manager import AlbumManager; manager = AlbumManager.from_env(); manager.__enter__(); manager.initialize_database(); manager.__exit__(None, None, None)"
```

或者更简单的方式，创建一个初始化脚本 `init_db.py`：

```python
from album_manager import AlbumManager

with AlbumManager.from_env() as manager:
    manager.initialize_database()
    print("✅ 数据库初始化成功！")
```

然后运行：
```bash
python init_db.py
```

### 步骤 5：开始使用

现在您可以正常使用所有命令，数据将保存到 MySQL：

```bash
# 上传文件夹
python cli.py upload-folder "你的文件夹路径" --enable-db

# 查看相册
python cli.py list-albums

# 生成 HTML
python cli.py generate-html
```

## 📊 验证配置

检查数据库表是否创建成功：

```bash
mysql -u imgbb_user -p imgbb_albums -e "SHOW TABLES;"
```

应该看到：
```
+-------------------------+
| Tables_in_imgbb_albums  |
+-------------------------+
| albums                  |
| images                  |
+-------------------------+
```

## 🔄 从 SQLite 切换到 MySQL

如果您之前使用 SQLite，现在想切换到 MySQL：

1. 修改 `.env` 文件中的 `DB_TYPE=mysql`
2. 配置 MySQL 连接信息
3. 重新上传图片（或导出/导入数据）

## ⚠️ 注意事项

1. **备份数据**：切换数据库前请备份现有数据
2. **密码安全**：不要将 `.env` 文件提交到版本控制系统
3. **性能**：MySQL 适合多用户场景，单用户使用 SQLite 更简单

## 🐛 常见问题

### 连接被拒绝

检查 MySQL 服务是否运行：
```bash
# Linux
sudo systemctl status mysql

# Windows
net start MySQL
```

### 权限错误

确保用户有正确的权限：
```sql
SHOW GRANTS FOR 'imgbb_user'@'localhost';
```

### 字符编码问题

确保使用 utf8mb4：
```sql
SHOW CREATE DATABASE imgbb_albums;
```

## 📚 更多信息

查看完整文档：`MYSQL_SETUP_GUIDE.md`
