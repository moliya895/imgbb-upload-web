# 数据库集成使用指南

## 概述

批量上传器现在支持将上传记录保存到本地 SQLite 数据库，方便后续查询和管理。

## 功能特性

- ✅ 自动保存上传记录到本地数据库
- ✅ 支持相册和图片的映射关系
- ✅ 数据库操作失败不影响上传流程
- ✅ 可选启用，向后兼容
- ✅ 自定义数据库路径

## 使用方法

### 1. 启用数据库功能

在批量上传时添加 `--enable-db` 参数：

```bash
python cli.py batch /path/to/images --enable-db
```

### 2. 自定义数据库路径

使用 `--db-path` 参数指定数据库文件路径：

```bash
python cli.py batch /path/to/images --enable-db --db-path my_albums.db
```

### 3. 完整示例

```bash
# 批量上传并保存到数据库
python cli.py batch ./photos --enable-db --recursive --concurrent 5

# 使用自定义数据库路径
python cli.py batch ./photos --enable-db --db-path ./data/albums.db

# 生成 HTML 相册并保存到数据库
python cli.py batch ./photos --enable-db --output-html album.html
```

## 数据库结构

### albums 表

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER | 主键 |
| name | TEXT | 相册名称（唯一） |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

### images 表

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER | 主键 |
| album_id | INTEGER | 相册 ID（外键） |
| file_name | TEXT | 文件名 |
| file_path | TEXT | 本地文件路径（唯一） |
| url | TEXT | ImgBB 图片 URL |
| display_url | TEXT | ImgBB 展示页面 URL |
| delete_url | TEXT | ImgBB 删除 URL |
| size | INTEGER | 文件大小（字节） |
| uploaded_at | TIMESTAMP | 上传时间 |

## 错误处理

数据库操作失败不会影响上传流程：

- 如果数据库初始化失败，会记录错误日志但继续上传
- 如果保存记录失败（如文件路径重复），会记录警告但继续上传
- 所有数据库异常都会被捕获并记录到日志中

## 日志示例

```
2024-01-15 10:35:32,890 - batch_uploader - INFO - 数据库记录保存成功: beach.jpg -> vacation-2024
2024-01-15 10:35:33,067 - batch_uploader - WARNING - 数据库记录保存失败（可能已存在）: sunset.jpg
2024-01-15 10:35:34,123 - batch_uploader - ERROR - 保存到数据库时发生异常: unable to open database file
```

## 向后兼容

如果不使用 `--enable-db` 参数，批量上传器将保持原有行为，不会创建或使用数据库。

## 后续功能

数据库集成为以下功能奠定了基础：

- 相册查询和管理
- 图片搜索和过滤
- 增强的 HTML 相册生成
- 数据导出（JSON、Markdown）
- 数据库统计和维护

这些功能将在后续任务中实现。

## 注意事项

1. 数据库文件默认保存在当前目录，名为 `imgbb_albums.db`
2. 如果数据库文件不存在，会自动创建
3. 相册名称基于文件夹的相对路径
4. 文件路径必须唯一，重复上传同一文件会记录警告
5. 数据库使用 SQLite，无需额外安装数据库服务器
