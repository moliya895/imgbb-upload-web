# SQLAlchemy 迁移指南

## 📋 概述

项目已升级为使用 SQLAlchemy ORM 框架，提供更强大和灵活的数据库支持。

## 🆕 新增文件

1. **`models.py`** - SQLAlchemy 数据模型定义
2. **`album_manager_sqlalchemy.py`** - 新的数据库管理器（SQLAlchemy 版本）
3. **`migrate_to_sqlalchemy.py`** - 数据迁移脚本
4. **`test_sqlalchemy.py`** - 测试脚本
5. **`SQLALCHEMY_GUIDE.md`** - 完整使用指南

## 🔄 迁移步骤

### 步骤 1：安装依赖

```bash
# 基础安装（SQLite）
pip install sqlalchemy>=2.0.0

# 如果使用 MySQL
pip install sqlalchemy>=2.0.0 pymysql>=1.1.0

# 如果使用 PostgreSQL
pip install sqlalchemy>=2.0.0 psycopg2-binary>=2.9.0
```

### 步骤 2：备份现有数据

```bash
# 备份 SQLite 数据库
cp imgbb_albums.db imgbb_albums.db.backup
```

### 步骤 3：测试新版本

```bash
# 运行测试脚本
python test_sqlalchemy.py
```

### 步骤 4：迁移数据（可选）

如果您想保留现有数据：

```bash
# 迁移数据到新数据库
python migrate_to_sqlalchemy.py

# 验证新数据库
python -c "from album_manager_sqlalchemy import AlbumManager; m = AlbumManager.from_env(); m.initialize_database(); print('OK')"
```

### 步骤 5：更新代码

将代码中的导入语句更新为：

```python
# 旧版本
from album_manager import AlbumManager

# 新版本
from album_manager_sqlalchemy import AlbumManager
```

或者，重命名文件：

```bash
# 备份旧文件
mv album_manager.py album_manager_old.py

# 使用新文件
mv album_manager_sqlalchemy.py album_manager.py
```

## 🎯 主要变化

### 1. 数据库连接方式

**旧版本：**
```python
manager = AlbumManager(db_path="imgbb_albums.db")
```

**新版本：**
```python
# 方式 1：使用 DATABASE_URL
manager = AlbumManager(database_url="sqlite:///imgbb_albums.db")

# 方式 2：从环境变量
manager = AlbumManager.from_env()
```

### 2. 支持多种数据库

**SQLite：**
```python
manager = AlbumManager(database_url="sqlite:///imgbb_albums.db")
```

**MySQL：**
```python
manager = AlbumManager(
    database_url="mysql+pymysql://user:password@localhost:3306/imgbb_albums?charset=utf8mb4"
)
```

**PostgreSQL：**
```python
manager = AlbumManager(
    database_url="postgresql://user:password@localhost:5432/imgbb_albums"
)
```

### 3. ORM 模型

现在可以直接使用 ORM 模型：

```python
from models import Album, Image

with AlbumManager.from_env() as manager:
    # 直接查询模型
    albums = manager.session.query(Album).all()
    
    # 使用关系
    for album in albums:
        print(f"{album.name}: {len(album.images)} 张图片")
```

## 📊 API 兼容性

所有原有的 API 方法都保持兼容：

- ✅ `initialize_database()`
- ✅ `create_album(name)`
- ✅ `get_or_create_album(name)`
- ✅ `list_albums(search)`
- ✅ `get_album_details(album_name)`
- ✅ `add_image(...)`
- ✅ `list_images(...)`
- ✅ `delete_image(image_id)`
- ✅ `delete_album(album_name)`
- ✅ `clean_empty_albums()`
- ✅ `get_statistics()`

## 🚀 新功能

### 1. 连接池

自动管理数据库连接，提高并发性能。

### 2. 事务管理

自动处理事务提交和回滚：

```python
with AlbumManager.from_env() as manager:
    # 所有操作在一个事务中
    manager.create_album("相册1")
    manager.create_album("相册2")
    # 自动提交
```

### 3. 类型安全

更好的 IDE 代码提示和类型检查。

### 4. 高级查询

可以使用 SQLAlchemy 的强大查询功能：

```python
from sqlalchemy import func

with AlbumManager.from_env() as manager:
    # 复杂查询
    result = manager.session.query(
        Album.name,
        func.count(Image.id).label('count'),
        func.sum(Image.size).label('total_size')
    ).join(Image).group_by(Album.id).all()
```

## ⚙️ 配置示例

### .env 文件配置

```env
# 方式 1：使用 DATABASE_URL（推荐）
DATABASE_URL=sqlite:///imgbb_albums.db

# 方式 2：使用分离的配置
DB_TYPE=sqlite
DB_PATH=imgbb_albums.db

# MySQL 示例
# DATABASE_URL=mysql+pymysql://imgbb_user:password@localhost:3306/imgbb_albums?charset=utf8mb4

# PostgreSQL 示例
# DATABASE_URL=postgresql://imgbb_user:password@localhost:5432/imgbb_albums
```

## 🐛 故障排除

### 问题 1：导入错误

```
ImportError: cannot import name 'AlbumManager' from 'album_manager_sqlalchemy'
```

**解决方案：**
```bash
pip install sqlalchemy>=2.0.0
```

### 问题 2：MySQL 连接失败

```
ModuleNotFoundError: No module named 'pymysql'
```

**解决方案：**
```bash
pip install pymysql
```

### 问题 3：数据迁移失败

**解决方案：**
1. 检查旧数据库文件是否存在
2. 确保有写入权限
3. 查看详细错误信息

## 📚 更多信息

- **完整指南**：查看 `SQLALCHEMY_GUIDE.md`
- **测试脚本**：运行 `python test_sqlalchemy.py`
- **数据迁移**：运行 `python migrate_to_sqlalchemy.py`

## 💡 建议

1. **开发环境**：先在开发环境测试新版本
2. **备份数据**：迁移前务必备份数据库
3. **逐步迁移**：可以先保留旧版本，逐步切换
4. **性能测试**：测试新版本的性能是否满足需求

## ✅ 验证清单

- [ ] 安装了 SQLAlchemy
- [ ] 备份了现有数据库
- [ ] 运行了测试脚本
- [ ] 配置了环境变量
- [ ] 更新了代码导入
- [ ] 测试了所有功能
- [ ] 验证了数据完整性

## 🎉 完成

恭喜！您已成功迁移到 SQLAlchemy 版本。现在可以享受更强大和灵活的数据库支持了！
