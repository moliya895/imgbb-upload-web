# HTML 生成器使用指南

## 概述

HTML 生成器（`html_generator.py`）从 SQLite 数据库读取相册和图片信息，生成功能丰富的 HTML 相册页面。

## 功能特性

### ✨ 核心功能

1. **响应式网格布局**
   - 使用 CSS Grid 自动适配不同屏幕尺寸
   - 移动端友好设计
   - 平板和桌面端优化显示

2. **相册导航**
   - 顶部相册按钮快速切换
   - 下拉菜单筛选相册
   - 显示每个相册的图片数量

3. **实时搜索**
   - 按文件名搜索图片
   - 即时过滤显示结果
   - 无需刷新页面

4. **图片操作**
   - 查看原图（新标签页打开）
   - 下载图片
   - 删除图片（带确认提示）

5. **图片懒加载**
   - 使用 Intersection Observer API
   - 提升页面加载性能
   - 节省带宽

6. **美观界面**
   - 渐变背景
   - 卡片式设计
   - 悬停动画效果
   - Emoji 图标

## 使用方法

### 基本用法

```python
from album_manager import AlbumManager
from html_generator import HTMLGenerator

# 创建相册管理器
with AlbumManager("imgbb_albums.db") as manager:
    # 创建 HTML 生成器
    generator = HTMLGenerator(manager)
    
    # 生成所有相册的 HTML 页面
    generator.generate_album_page("albums.html")
```

### 生成单个相册

```python
# 只生成指定相册的 HTML 页面
generator.generate_album_page("vacation.html", album_name="vacation-2024")
```

### 自定义输出路径

```python
# 指定输出文件路径
generator.generate_album_page("output/my_albums.html")
```

## API 参考

### HTMLGenerator 类

#### `__init__(album_manager: AlbumManager)`

初始化 HTML 生成器。

**参数：**
- `album_manager`: AlbumManager 实例

#### `generate_album_page(output_path: str = "albums.html", album_name: Optional[str] = None) -> bool`

生成 HTML 相册页面。

**参数：**
- `output_path`: 输出 HTML 文件路径，默认为 `albums.html`
- `album_name`: 可选的相册名称，如果指定则只生成该相册的页面

**返回：**
- `True`: 生成成功
- `False`: 生成失败

## HTML 页面功能

### 搜索框

在页面顶部的搜索框中输入文件名关键词，即可实时过滤图片。

### 相册筛选

使用下拉菜单或点击相册按钮，可以快速切换到指定相册。

### 图片操作

将鼠标悬停在图片上，会显示操作按钮：

- **👁️ 查看**：在新标签页中打开原图
- **⬇️ 下载**：下载图片到本地
- **🗑️ 删除**：删除图片（会弹出确认对话框）

### 响应式设计

页面会根据屏幕尺寸自动调整布局：

- **桌面端**：多列网格布局
- **平板端**：2-3 列布局
- **移动端**：单列布局

## 示例

### 完整示例

```python
import logging
from album_manager import AlbumManager
from html_generator import HTMLGenerator

# 配置日志
logging.basicConfig(level=logging.INFO)

# 使用相册管理器
with AlbumManager("imgbb_albums.db") as manager:
    # 初始化数据库（如果需要）
    manager.initialize_database()
    
    # 创建 HTML 生成器
    generator = HTMLGenerator(manager)
    
    # 生成所有相册的 HTML
    if generator.generate_album_page("all_albums.html"):
        print("✓ 成功生成所有相册的 HTML 页面")
    
    # 生成单个相册的 HTML
    if generator.generate_album_page("vacation.html", "vacation-2024"):
        print("✓ 成功生成 vacation-2024 相册的 HTML 页面")
```

## 技术细节

### CSS 特性

- **Flexbox** 和 **Grid** 布局
- **媒体查询**实现响应式设计
- **CSS 过渡动画**提升用户体验
- **渐变背景**和**阴影效果**

### JavaScript 特性

- **Intersection Observer API** 实现图片懒加载
- **事件监听器**处理搜索和筛选
- **DOM 操作**动态显示/隐藏元素
- **确认对话框**防止误删除

### 性能优化

1. **懒加载**：图片只在进入视口时才加载
2. **CSS 优化**：使用 transform 而非 position 实现动画
3. **事件委托**：减少事件监听器数量
4. **最小化 DOM 操作**：批量更新样式

## 浏览器兼容性

支持所有现代浏览器：

- ✅ Chrome 58+
- ✅ Firefox 55+
- ✅ Safari 12.1+
- ✅ Edge 79+

**注意：** Intersection Observer API 在旧版浏览器中可能不支持。

## 故障排除

### 问题：HTML 页面显示空白

**解决方案：**
1. 检查数据库中是否有相册和图片数据
2. 查看浏览器控制台是否有 JavaScript 错误
3. 确认图片 URL 是否有效

### 问题：图片不显示

**解决方案：**
1. 检查 ImgBB 图片链接是否有效
2. 确认网络连接正常
3. 查看浏览器控制台的网络请求

### 问题：搜索功能不工作

**解决方案：**
1. 检查浏览器是否支持 JavaScript
2. 查看浏览器控制台是否有错误
3. 确认 HTML 文件完整无损

## 自定义样式

如果需要自定义样式，可以修改 `html_generator.py` 中的 `_get_css()` 方法：

```python
def _get_css(self) -> str:
    """获取 CSS 样式"""
    return """
        /* 在这里添加或修改 CSS 样式 */
        body {
            background: linear-gradient(135deg, #your-color-1 0%, #your-color-2 100%);
        }
        /* ... */
    """
```

## 相关文档

- [相册管理器使用指南](DATABASE_INTEGRATION_GUIDE.md)
- [快速开始指南](QUICK_START.md)
- [README](README.md)
