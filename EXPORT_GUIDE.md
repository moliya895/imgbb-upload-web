# 相册导出功能使用指南

## 概述

导出模块（ExportModule）提供将相册信息导出为 JSON 和 Markdown 格式的功能，方便备份、分享和查看相册数据。

## 功能特性

- ✅ 导出所有相册或指定相册
- ✅ 支持 JSON 和 Markdown 两种格式
- ✅ 自动添加时间戳，避免文件覆盖
- ✅ Markdown 格式包含图片缩略图和链接
- ✅ 完整的相册和图片信息

## 使用方法

### 1. Python 代码方式

#### 导出所有相册为 JSON

```python
from album_manager import AlbumManager
from export_module import ExportModule

# 创建相册管理器和导出模块
with AlbumManager("imgbb_albums.db") as manager:
    export_module = ExportModule(manager)
    
    # 导出所有相册为 JSON
    export_module.export_to_json("albums_export.json")
```

#### 导出指定相册为 JSON

```python
from album_manager import AlbumManager
from export_module import ExportModule

with AlbumManager("imgbb_albums.db") as manager:
    export_module = ExportModule(manager)
    
    # 导出指定相册
    export_module.export_to_json(
        "vacation_export.json",
        album_name="vacation-2024"
    )
```

#### 导出所有相册为 Markdown

```python
from album_manager import AlbumManager
from export_module import ExportModule

with AlbumManager("imgbb_albums.db") as manager:
    export_module = ExportModule(manager)
    
    # 导出所有相册为 Markdown
    export_module.export_to_markdown("albums_export.md")
```

#### 导出指定相册为 Markdown

```python
from album_manager import AlbumManager
from export_module import ExportModule

with AlbumManager("imgbb_albums.db") as manager:
    export_module = ExportModule(manager)
    
    # 导出指定相册为 Markdown
    export_module.export_to_markdown(
        "work_export.md",
        album_name="work-2024"
    )
```

### 2. 使用演示脚本

运行提供的演示脚本：

```bash
python demo_export.py
```

该脚本会：
1. 列出所有相册
2. 导出所有相册为 JSON
3. 导出所有相册为 Markdown
4. 导出第一个相册为 JSON（如果存在）

## 导出格式说明

### JSON 格式

JSON 导出包含完整的相册和图片信息：

```json
{
  "export_time": "2024-01-15 16:00:00",
  "total_albums": 2,
  "total_images": 10,
  "albums": [
    {
      "name": "vacation-2024",
      "image_count": 5,
      "created_at": "2024-01-15 10:30:00",
      "updated_at": "2024-01-15 15:45:00",
      "images": [
        {
          "file_name": "beach.jpg",
          "url": "https://i.ibb.co/xxxxx/beach.jpg",
          "display_url": "https://ibb.co/xxxxx",
          "delete_url": "https://ibb.co/xxxxx/delete",
          "size": 2048576,
          "uploaded_at": "2024-01-15 10:35:00"
        }
      ]
    }
  ]
}
```

**字段说明：**
- `export_time`: 导出时间
- `total_albums`: 相册总数
- `total_images`: 图片总数
- `albums`: 相册列表
  - `name`: 相册名称
  - `image_count`: 图片数量
  - `created_at`: 创建时间
  - `updated_at`: 更新时间
  - `images`: 图片列表
    - `file_name`: 文件名
    - `url`: 图片直链
    - `display_url`: 展示页面链接
    - `delete_url`: 删除链接
    - `size`: 文件大小（字节）
    - `uploaded_at`: 上传时间

### Markdown 格式

Markdown 导出生成格式化的文档，包含：

1. **标题和统计信息**
   - 导出时间
   - 相册总数
   - 图片总数

2. **相册列表**
   - 每个相册一个章节
   - 相册基本信息（图片数量、创建时间、更新时间）
   - 图片表格（缩略图、文件名、大小、上传时间、链接）

**示例：**

```markdown
# ImgBB 相册导出

**导出时间**: 2024-01-15 16:00:00
**相册总数**: 2
**图片总数**: 10

---

## 相册: vacation-2024

- **图片数量**: 5
- **创建时间**: 2024-01-15 10:30:00
- **更新时间**: 2024-01-15 15:45:00

| 缩略图 | 文件名 | 大小 | 上传时间 | 链接 |
|--------|--------|------|----------|------|
| <img src="..." height="100" /> | beach.jpg | 1.95 MB | 2024-01-15 10:35:00 | [查看](...) / [原图](...) / [删除](...) |
```

## 文件命名规则

导出的文件会自动添加时间戳，避免覆盖已有文件：

- 输入：`albums_export.json`
- 输出：`albums_export_20240115_160000.json`

时间戳格式：`YYYYMMDD_HHMMSS`

## 使用场景

### 1. 数据备份

定期导出相册数据为 JSON 格式，作为备份：

```python
from album_manager import AlbumManager
from export_module import ExportModule
from datetime import datetime

with AlbumManager("imgbb_albums.db") as manager:
    export_module = ExportModule(manager)
    
    # 导出到备份目录
    backup_file = f"backups/albums_backup.json"
    export_module.export_to_json(backup_file)
```

### 2. 相册分享

导出为 Markdown 格式，方便在 GitHub、博客等平台分享：

```python
from album_manager import AlbumManager
from export_module import ExportModule

with AlbumManager("imgbb_albums.db") as manager:
    export_module = ExportModule(manager)
    
    # 导出特定相册
    export_module.export_to_markdown(
        "shared_album.md",
        album_name="public-photos"
    )
```

### 3. 数据分析

导出为 JSON 格式，用于数据分析或迁移：

```python
import json
from album_manager import AlbumManager
from export_module import ExportModule

with AlbumManager("imgbb_albums.db") as manager:
    export_module = ExportModule(manager)
    
    # 导出数据
    export_module.export_to_json("data_export.json")

# 读取并分析数据
with open("data_export_*.json", "r") as f:
    data = json.load(f)
    
    # 统计分析
    total_size = sum(
        img["size"] 
        for album in data["albums"] 
        for img in album["images"]
    )
    print(f"总存储空间: {total_size / 1024 / 1024:.2f} MB")
```

## 注意事项

1. **数据库连接**：使用 `with` 语句确保数据库连接正确关闭
2. **文件权限**：确保有写入目标目录的权限
3. **大量数据**：导出大量相册时可能需要一些时间
4. **时间戳**：文件名会自动添加时间戳，无需担心覆盖

## 错误处理

导出模块会自动处理常见错误：

- **相册不存在**：返回 `False` 并记录错误日志
- **写入失败**：返回 `False` 并记录错误信息
- **数据库错误**：抛出异常，需要在调用代码中处理

**示例：**

```python
from album_manager import AlbumManager
from export_module import ExportModule

try:
    with AlbumManager("imgbb_albums.db") as manager:
        export_module = ExportModule(manager)
        
        success = export_module.export_to_json(
            "export.json",
            album_name="nonexistent"
        )
        
        if not success:
            print("导出失败，请检查相册名称")
            
except Exception as e:
    print(f"发生错误: {e}")
```

## 完整示例

查看 `demo_export.py` 获取完整的使用示例。

## 相关文档

- [快速开始指南](QUICK_START.md)
- [相册管理功能](README.md)
- [批量上传指南](QUICK_START_BATCH.md)
