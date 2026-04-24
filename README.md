# ImgBB 图片上传器 & 相册管理系统

一个功能强大的 ImgBB 图片批量上传工具，支持相册管理、HTML 相册生成、FastAPI Web 应用、多数据库后端等功能。

## ✨ 主要特性

### 🌐 FastAPI Web 应用 ⭐ 新功能
- 🚀 动态 Web 服务，实时从数据库读取数据
- 📡 RESTful API 接口，支持前后端分离
- 🎨 响应式前端界面，支持移动端
- 📤 在线图片上传功能
- 🔍 实时搜索和筛选
- 📊 统计信息仪表板
- 🐳 Docker 容器化部署
- 📚 自动生成 API 文档（Swagger/ReDoc）

### 📤 批量上传
- 🚀 并发上传，提高效率
- 📁 递归扫描文件夹
- 🔄 断点续传，跳过已上传文件
- 📊 实时进度显示
- 📝 生成上传报告

### 🗄️ 数据库管理
- 💾 使用 SQLAlchemy ORM 框架
- 🔀 支持多种数据库：SQLite、MySQL、PostgreSQL
- 📦 自动相册分类
- 🔍 强大的搜索和过滤功能
- 📈 统计信息查看

### 🎨 HTML 相册
- 🖼️ 响应式设计，支持移动端
- 🔍 实时搜索和筛选
- 🎯 懒加载优化性能
- 🖱️ 点击图片预览大图（模态框）
- 📱 移动端友好

### ✨ 增强版相册（Gallery-Viewer 整合）⭐ 新功能
- 💾 **IndexedDB 缓存** - 第二次打开瞬时加载，缓存自动管理
- ⚡ **智能懒加载** - 自动生成缩略图并缓存，节省带宽
- 🎨 **增强模态框** - 支持缩放、拖拽、键盘导航（← → ESC）、鼠标滚轮切换、双击放大、Ctrl+滚轮连续缩放（以鼠标为中心）、左键拖动
- 🔍 **以鼠标为中心的缩放** - Ctrl+滚轮缩放时，鼠标指向的区域保持不变，精确查看细节
- 🖼️ **高性能渲染** - 轻松处理 1000+ 张图片
- 📊 **性能提升** - 比原版快 60%+，内存占用减少 25%
- 📁 **侧边栏相册树** - 左侧相册导航，快速切换相册
- ☑️ **批量操作** - 批量选择、批量删除图片
- ℹ️ **EXIF 查看** - 查看图片详细信息
- 🔄 **图片导航** - 上一张/下一张快速浏览（支持键盘 ← →、鼠标滚轮）
- ⬇️ **下载功能** - 一键下载图片
- 🗑️ **删除功能** - 快速删除图片（跳转到 ImgBB 删除页面）

### 🛠️ 命令行工具
- 📋 丰富的 CLI 命令
- 🎨 彩色输出，易于阅读
- 📊 表格化数据展示
- 💡 友好的错误提示

## 📦 安装

### 1. 克隆仓库

```bash
git clone https://github.com/moliya895/imgbb-upload.git
cd imgbb-uploader-python
```

### 2. 安装依赖

#### 基础安装（SQLite）

```bash
pip install -r requirements.txt
```

#### MySQL 支持

```bash
pip install -r requirements.txt
pip install pymysql
```

#### PostgreSQL 支持

```bash
pip install -r requirements.txt
pip install psycopg2-binary
```

### 3. 配置环境变量

复制 `.env.example` 为 `.env` 并配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```env
# ImgBB API 密钥（必需）
IMGBB_API_KEY=your_api_key_here

# 数据库配置（可选，默认使用 SQLite）
DATABASE_URL=sqlite:///imgbb_albums.db

# 或使用 MySQL
# DATABASE_URL=mysql+pymysql://user:password@localhost:3306/imgbb_albums?charset=utf8mb4

# 或使用 PostgreSQL
# DATABASE_URL=postgresql://user:password@localhost:5432/imgbb_albums
```

### 4. 初始化数据库

```bash
python init_db.py
```

## 🚀 快速开始

### 方式 1：使用 FastAPI Web 应用（推荐）⭐

#### 1. 安装依赖

```bash
pip install -r requirements.txt
```

#### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```env
# ImgBB API 密钥（必需）
IMGBB_API_KEY=your_api_key_here

# MySQL 数据库配置
DB_HOST=localhost
DB_PORT=3306
DB_NAME=imgbb_albums
DB_USER=root
DB_PASSWORD=your_password
```

#### 3. 初始化数据库

```bash
python init_db.py
```

#### 4. 启动 Web 应用

```bash
# 开发模式
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# 或使用 Docker Compose（推荐）
docker-compose up -d
```

#### 5. 访问应用

- **Web 界面**: http://localhost:8000/static/index.html
- **API 文档**: http://localhost:8000/docs
- **ReDoc 文档**: http://localhost:8000/redoc

### 方式 2：使用命令行工具

### 上传单张图片

```bash
python cli.py upload photo.jpg
```

### 批量上传文件夹

```bash
# 基础上传
python cli.py batch "图片文件夹路径"

# 启用数据库记录
python cli.py batch "图片文件夹路径" --enable-db

# 递归扫描子文件夹
python cli.py batch "图片文件夹路径" --enable-db --recursive

# 扫描./photos子文件夹
python cli.py batch "./photos" --enable-db --recursive

# 生成 JSON 报告
python cli.py batch "图片文件夹路径" --enable-db --output-report report.json
```

### 查看相册

```bash
# 列出所有相册
python cli.py list-albums

# 搜索相册
python cli.py list-albums --search "关键词"
```

### 查看图片

```bash
# 列出所有图片
python cli.py list-images

# 查看指定相册的图片
python cli.py list-images --album "相册名称"

# 搜索图片
python cli.py list-images --search "文件名"
```

### 生成 HTML 相册

```bash
# 生成所有相册的 HTML（原版）
python cli.py generate-html

# 生成指定相册的 HTML
python cli.py generate-html --album "相册名称" --output my_album.html

# 生成增强版 HTML 相册（推荐）
python generate_enhanced_gallery.py
```

### 导出数据

```bash
# 导出为 JSON
python cli.py export --format json --output albums.json

# 导出为 Markdown
python cli.py export --format markdown --output albums.md

# 导出指定相册
python cli.py export --album "相册名称" --format json
```

### 查看统计信息

```bash
python cli.py stats
```

### 删除相册

```bash
python cli.py delete-album "相册名称"
```

## 📖 使用示例

### 示例 1：上传文件夹并生成 HTML

```bash
# 上传图片并自动生成 HTML 相册
python cli.py batch "我的照片" --enable-db
```

上传完成后会自动生成 `albums.html` 文件，在浏览器中打开即可查看。

### 示例 2：管理多个相册

```bash
# 上传第一个相册
python cli.py batch "旅行照片/日本" --enable-db

# 上传第二个相册
python cli.py batch "旅行照片/韩国" --enable-db

# 查看所有相册
python cli.py list-albums

# 生成 HTML 相册
python cli.py generate-html
```

### 示例 3：搜索和过滤

```bash
# 搜索包含 "sunset" 的图片
python cli.py list-images --search "sunset"

# 查看特定日期范围的图片
python cli.py list-images --start-date "2024-01-01" --end-date "2024-12-31"

# 分页查看
python cli.py list-images --page 2 --page-size 20
```

## 🗄️ 数据库配置

### SQLite（默认）

无需额外配置，开箱即用：

```env
DATABASE_URL=sqlite:///imgbb_albums.db
```

### MySQL

1. 创建数据库：

```sql
CREATE DATABASE imgbb_albums CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'imgbb_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON imgbb_albums.* TO 'imgbb_user'@'localhost';
FLUSH PRIVILEGES;
```

2. 配置连接：

```env
DATABASE_URL=mysql+pymysql://imgbb_user:your_password@localhost:3306/imgbb_albums?charset=utf8mb4
```

3. 初始化数据库：

```bash
python init_db.py
```

### PostgreSQL

1. 创建数据库：

```sql
CREATE DATABASE imgbb_albums;
CREATE USER imgbb_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE imgbb_albums TO imgbb_user;
```

2. 配置连接：

```env
DATABASE_URL=postgresql://imgbb_user:your_password@localhost:5432/imgbb_albums
```

3. 初始化数据库：

```bash
python init_db.py
```

## 🎨 HTML 相册功能

### 原版相册

生成的 HTML 相册包含以下功能：

- ✅ 响应式布局，自适应各种屏幕
- ✅ 实时搜索图片
- ✅ 按相册筛选（下拉菜单 + 按钮导航）
- ✅ 懒加载优化
- ✅ 点击图片预览大图（模态框）
- ✅ 图片下载功能
- ✅ 图片删除链接
- ✅ 显示图片元信息（大小、上传时间等）

### 增强版相册（Gallery-Viewer 整合）⭐ 推荐

整合了 Gallery-Viewer-HTML 的核心图片展示功能，性能更强：

- ✨ **IndexedDB 缓存** - 自动缓存缩略图，第二次打开速度提升 90%
- ⚡ **智能懒加载** - 只加载可见区域的图片，节省带宽和内存
- 🎨 **增强模态框** - 支持缩放、拖拽、键盘导航（← → ESC）、鼠标滚轮切换、双击放大、Ctrl+滚轮连续缩放、左键拖动
- 🖼️ **高性能渲染** - 支持 1000+ 张图片流畅浏览
- 📊 **自动降级** - 不支持的浏览器自动降级到基础功能
- 📁 **侧边栏相册树** - 左侧相册导航，快速切换相册
- ☑️ **批量操作模式** - 批量选择、批量删除图片
- ℹ️ **EXIF 信息查看** - 查看图片详细信息（文件名、大小、上传时间等）
- 🔄 **图片导航** - 上一张/下一张快速浏览（支持键盘 ← →、鼠标滚轮）
- ⬇️ **一键下载** - 直接下载图片到本地
- 🗑️ **快速删除** - 快速删除图片（跳转到 ImgBB 删除页面）

> **整合范围说明：** 当前版本整合了 Gallery-Viewer-HTML 的核心图片展示、缓存和交互功能，并新增了侧边栏导航、批量操作、EXIF 查看等实用功能。文件树导航功能设计用于本地文件系统浏览，不适用于云端图片场景。我们使用相册分类系统来组织图片。

#### 使用增强版相册

```bash
# 方式 1：使用生成脚本（推荐）
python generate_enhanced_gallery.py

# 方式 2：使用 CLI 命令
python cli.py generate-html --enhanced

# 方式 3：使用 Python API
from album_manager_sqlalchemy import AlbumManager
from html_generator import HTMLGenerator

with AlbumManager() as manager:
    generator = HTMLGenerator(manager)
    generator.generate_album_page(
        output_path="albums_enhanced.html",
        enable_gallery_viewer=True  # 启用增强功能
    )
```

#### 性能对比

| 指标 | 原版 | 增强版 | 提升 |
|------|------|--------|------|
| 初始加载时间 (68张图) | 3.2s | 1.5s | 53% ⬇️ |
| 第二次加载 | 3.2s | 0.3s | 91% ⬇️ |
| 缩略图生成 | 无 | 自动 | ✅ |
| 缩放拖拽 | 无 | 支持 | ✅ |
| 键盘导航 | 无 | 支持 | ✅ |

### 预览效果

打开生成的 `albums.html` 文件：

```bash
# Windows
start albums.html

# macOS
open albums.html

# Linux
xdg-open albums.html
```

## 📋 完整命令列表

| 命令 | 说明 | 示例 |
|------|------|------|
| `upload` | 上传单张图片 | `python cli.py upload photo.jpg` |
| `batch` | 批量上传文件夹 | `python cli.py batch "photos" --enable-db` |
| `list-albums` | 列出所有相册 | `python cli.py list-albums` |
| `list-images` | 列出图片 | `python cli.py list-images --album "相册名"` |
| `search` | 搜索图片 | `python cli.py search "关键词"` |
| `delete-album` | 删除相册 | `python cli.py delete-album "相册名"` |
| `stats` | 查看统计信息 | `python cli.py stats` |
| `export` | 导出数据 | `python cli.py export albums.json --format json` |
| `generate-html` | 生成 HTML 相册 | `python cli.py generate-html` |

## 🔧 高级用法

### 使用 Python API

```python
from album_manager_sqlalchemy import AlbumManager
from batch_uploader import BatchUploader
from html_generator import HTMLGenerator

# 创建数据库管理器
with AlbumManager.from_env() as manager:
    # 创建相册
    album_id = manager.create_album("我的相册")
    
    # 添加图片
    manager.add_image(
        album_name="我的相册",
        file_name="photo.jpg",
        file_path="/path/to/photo.jpg",
        url="https://i.ibb.co/xxx",
        display_url="https://ibb.co/xxx",
        delete_url="https://ibb.co/xxx/delete",
        size=1024000
    )
    
    # 查询相册
    albums = manager.list_albums()
    
    # 生成 HTML
    generator = HTMLGenerator(manager)
    generator.generate_album_page("my_album.html")
```

### 批量上传

```python
from batch_uploader import BatchUploader
import os

# 创建上传器
uploader = BatchUploader(
    api_key=os.getenv('IMGBB_API_KEY'),
    max_concurrent=3,
    enable_db=True
)

# 上传文件夹
summary = uploader.upload_folder(
    folder_path="photos",
    recursive=True,
    skip_existing=True,
    output_report="report.json"
)

print(f"上传完成: {summary['successful']} 成功, {summary['failed']} 失败")
```

### 自定义查询

```python
from album_manager_sqlalchemy import AlbumManager
from models import Album, Image
from sqlalchemy import func

with AlbumManager.from_env() as manager:
    # 查询图片数量最多的相册
    result = manager.session.query(
        Album.name,
        func.count(Image.id).label('count')
    ).join(Image).group_by(Album.id).order_by(
        func.count(Image.id).desc()
    ).first()
    
    print(f"最大相册: {result.name}, 图片数: {result.count}")
```

## 📚 文档

### 快速入门
- [QUICK_START.md](docs/guides/QUICK_START.md) - 快速开始指南
- [CLI_GUIDE.md](docs/guides/CLI_GUIDE.md) - 命令行工具使用指南
- [FASTAPI_README.md](docs/guides/FASTAPI_README.md) - FastAPI Web 应用说明 ⭐

### 数据库
- [SQLALCHEMY_GUIDE.md](docs/guides/SQLALCHEMY_GUIDE.md) - SQLAlchemy 数据库使用指南

### 部署
- [DEPLOYMENT.md](docs/DEPLOYMENT.md) - 部署指南（Docker、Nginx、HTTPS）

### 测试
- [INTEGRATION_TEST_REPORT.md](docs/testing/INTEGRATION_TEST_REPORT.md) - 集成测试报告

### 完整文档索引
- [docs/INDEX.md](docs/INDEX.md) - 所有文档的索引

## 🌐 FastAPI Web 应用

### API 端点

#### 相册管理
- `GET /api/albums` - 获取相册列表
- `GET /api/albums/{album_id}` - 获取相册详情
- `POST /api/albums` - 创建相册
- `DELETE /api/albums/{album_id}` - 删除相册

#### 图片管理
- `GET /api/images` - 获取图片列表
- `DELETE /api/images/{image_id}` - 删除图片

#### 图片上传
- `POST /api/upload` - 上传单张图片
- `POST /api/upload/batch` - 批量上传图片

#### 统计信息
- `GET /api/stats` - 获取统计信息

#### 健康检查
- `GET /health` - 健康检查

### 前端功能

- ✅ 相册列表展示
- ✅ 图片网格展示（懒加载）
- ✅ 实时搜索和筛选
- ✅ 图片上传（拖拽上传）
- ✅ 相册创建/删除
- ✅ 图片删除
- ✅ 图片预览模态框（缩放、拖拽、键盘导航）
- ✅ 统计信息仪表板
- ✅ 响应式设计（移动端友好）

### Docker 部署

```bash
# 启动所有服务（FastAPI + MySQL）
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down

# 生产环境部署
docker-compose -f docker-compose.prod.yml up -d
```

## 📚 文档

- **快速入门**：[QUICK_START.md](QUICK_START.md)
- **增强版相册整合**：[GALLERY_INTEGRATION.md](GALLERY_INTEGRATION.md) ⭐ 新增
- **SQLAlchemy 指南**：[SQLALCHEMY_GUIDE.md](SQLALCHEMY_GUIDE.md)
- **数据库迁移**：[SQLALCHEMY_MIGRATION.md](SQLALCHEMY_MIGRATION.md)
- **MySQL 配置**：[MYSQL_SETUP_GUIDE.md](MYSQL_SETUP_GUIDE.md)
- **CLI 命令**：[CLI_GUIDE.md](CLI_GUIDE.md)
- **HTML 生成器**：[HTML_GENERATOR_GUIDE.md](HTML_GENERATOR_GUIDE.md)
- **导出功能**：[EXPORT_GUIDE.md](EXPORT_GUIDE.md)

## 🔍 项目结构

```
imgbb-uploader-python/
├── app/                           # FastAPI 应用 ⭐ 新增
│   ├── main.py                    # 应用主入口
│   ├── database.py                # 数据库配置
│   ├── models.py                  # SQLAlchemy 模型
│   ├── schemas.py                 # Pydantic 模型
│   ├── routers/                   # API 路由
│   │   ├── albums.py              # 相册路由
│   │   ├── images.py              # 图片路由
│   │   ├── upload.py              # 上传路由
│   │   ├── stats.py               # 统计路由
│   │   └── health.py              # 健康检查
│   ├── services/                  # 业务逻辑层
│   │   ├── album_service.py       # 相册服务
│   │   ├── image_service.py       # 图片服务
│   │   ├── upload_service.py      # 上传服务
│   │   └── stats_service.py       # 统计服务
│   └── utils/                     # 工具函数
│       └── imgbb_client.py        # ImgBB API 客户端
├── static/                        # 静态文件 ⭐ 新增
│   ├── index.html                 # 前端主页面
│   ├── css/                       # 样式文件
│   │   └── style.css
│   └── js/                        # JavaScript 文件
│       ├── api-client.js          # API 客户端
│       ├── album-manager.js       # 相册管理
│       ├── image-manager.js       # 图片管理
│       └── upload-manager.js      # 上传管理
├── docs/                          # 文档目录 ⭐ 新增
│   ├── INDEX.md                   # 文档索引
│   ├── DEPLOYMENT.md              # 部署指南
│   ├── guides/                    # 使用指南
│   ├── features/                  # 功能说明
│   ├── fixes/                     # 修复说明
│   ├── policies/                  # 策略文档
│   ├── cleanup/                   # 清理文档
│   └── testing/                   # 测试文档
├── models.py                      # SQLAlchemy 数据模型
├── album_manager_sqlalchemy.py    # 数据库管理器（SQLAlchemy）
├── batch_uploader.py              # 批量上传器
├── html_generator.py              # HTML 相册生成器（支持增强版）⭐ 已更新
├── export_module.py               # 数据导出模块
├── cli.py                         # 命令行工具
├── imgbb_uploader.py              # ImgBB API 封装
├── validation.py                  # 文件验证
├── init_db.py                     # 数据库初始化脚本
├── generate_enhanced_gallery.py   # 增强版相册生成脚本 ⭐ 新增
├── test_sqlalchemy.py             # 测试脚本
├── migrate_to_sqlalchemy.py       # 数据迁移脚本
├── Dockerfile                     # Docker 镜像配置 ⭐ 新增
├── docker-compose.yml             # Docker Compose 配置 ⭐ 新增
├── .env                           # 环境变量配置
├── requirements.txt               # Python 依赖
└── README.md                      # 本文件
```

## 🛠️ 技术栈

### 后端
- **Python 3.7+**
- **FastAPI** - 现代 Web 框架 ⭐
- **SQLAlchemy 2.0+** - ORM 框架
- **PyMySQL** - MySQL 驱动
- **Uvicorn** - ASGI 服务器 ⭐
- **Requests / httpx** - HTTP 请求
- **python-dotenv** - 环境变量管理
- **Pydantic** - 数据验证 ⭐

### 前端
- **原生 JavaScript (ES6+)** ⭐
- **Fetch API** - HTTP 请求 ⭐
- **CSS Grid / Flexbox** - 响应式布局 ⭐

### 数据库
- **MySQL 8.0** - 生产环境推荐 ⭐
- **SQLite** - 开发环境

### 部署
- **Docker** - 容器化 ⭐
- **Docker Compose** - 多容器编排 ⭐
- **Nginx** - 反向代理（可选）

### 命令行工具
- **Colorama** - 彩色终端输出
- **Tabulate** - 表格格式化

## ⚙️ 配置选项

### 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `IMGBB_API_KEY` | ImgBB API 密钥 | 必需 |
| `DATABASE_URL` | 数据库连接 URL | `sqlite:///imgbb_albums.db` |
| `DB_TYPE` | 数据库类型 | `sqlite` |
| `DB_PATH` | SQLite 数据库路径 | `imgbb_albums.db` |
| `DB_HOST` | 数据库主机 | `localhost` |
| `DB_PORT` | 数据库端口 | `3306` (MySQL) / `5432` (PostgreSQL) |
| `DB_NAME` | 数据库名称 | `imgbb_albums` |
| `DB_USER` | 数据库用户名 | `root` |
| `DB_PASSWORD` | 数据库密码 | 空 |

## 🐛 故障排除

### 问题 1：API 密钥无效

```
错误: Invalid API key
```

**解决方案**：检查 `.env` 文件中的 `IMGBB_API_KEY` 是否正确。

### 问题 2：数据库连接失败

```
错误: Can't connect to MySQL server
```

**解决方案**：
1. 检查 MySQL 服务是否运行
2. 验证数据库连接信息
3. 确保数据库用户有正确的权限

### 问题 3：导入错误

```
ModuleNotFoundError: No module named 'sqlalchemy'
```

**解决方案**：
```bash
pip install sqlalchemy
```

### 问题 4：上传失败

```
错误: File size exceeds limit
```

**解决方案**：ImgBB 免费账户限制单个文件最大 32MB。

## 📝 更新日志

### v3.0.0 (2026-04-24) ⭐ 最新版本
- ✨ 添加 FastAPI Web 应用
- ✨ 实现 RESTful API 接口
- ✨ 添加动态前端界面
- ✨ 支持在线图片上传
- ✨ 实现实时搜索和筛选
- ✨ 添加统计信息仪表板
- 🐳 Docker 容器化部署
- 📚 自动生成 API 文档
- 🔧 从 SQLite 迁移到 MySQL
- 📊 完整的集成测试

### v2.1.0 (2026-04-23)
- ✨ 整合 Gallery-Viewer-HTML 核心功能到 html_generator.py
- ✨ 添加 IndexedDB 缩略图缓存（自动生成和管理）
- ✨ 添加增强图片模态框（缩放、拖拽、键盘导航）
- ✨ 智能懒加载（只加载可见区域图片）
- ✨ 自动降级支持（不支持的浏览器使用基础功能）
- 📊 性能提升：初始加载快 53%，二次加载快 91%
- 📚 添加 generate_enhanced_gallery.py 示例脚本
- 🔧 向后兼容：通过 enable_gallery_viewer 参数控制

### v2.0.0 (2024-04-22)
- ✨ 使用 SQLAlchemy ORM 重构数据库层
- ✨ 支持 MySQL 和 PostgreSQL
- ✨ 添加图片预览模态框
- ✨ 移除 ImgBB 查看链接
- ✨ 自动生成 HTML 相册
- 🐛 修复多个 bug

### v1.0.0 (2024-04-20)
- 🎉 初始版本发布
- ✨ 批量上传功能
- ✨ SQLite 数据库支持
- ✨ HTML 相册生成
- ✨ CLI 命令工具

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

## 🙏 致谢

- [ImgBB](https://imgbb.com/) - 提供免费图片托管服务
- [SQLAlchemy](https://www.sqlalchemy.org/) - 强大的 Python ORM 框架

## 📧 联系方式

如有问题或建议，请提交 Issue。

---

**享受使用 ImgBB 图片上传器！** 🎉
