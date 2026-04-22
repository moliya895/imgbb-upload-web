"""
ImgBB HTML 相册生成器 - 增强版
整合 Gallery-Viewer-HTML 的核心功能：
- 虚拟滚动和懒加载
- IndexedDB 缓存
- 图片模态框
- 响应式布局
"""

import logging
from typing import Optional, List, Dict, Any
from pathlib import Path
from album_manager_sqlalchemy import AlbumManager


class HTMLGeneratorEnhanced:
    """增强版 HTML 相册生成器"""
    
    def __init__(self, album_manager: AlbumManager):
        """
        初始化增强版 HTML 生成器
        
        参数：
            album_manager: AlbumManager 实例
        """
        self.album_manager = album_manager
        self.logger = logging.getLogger(__name__)
    
    def generate_album_page(
        self,
        output_path: str = "albums_enhanced.html",
        album_name: Optional[str] = None,
        enable_virtual_scroll: bool = False,
        enable_cache: bool = True
    ) -> bool:
        """
        生成增强版 HTML 相册页面
        
        参数：
            output_path: 输出 HTML 文件路径
            album_name: 可选的相册名称
            enable_virtual_scroll: 是否启用虚拟滚动
            enable_cache: 是否启用 IndexedDB 缓存
        
        返回：
            True 表示生成成功，False 表示失败
        """
        try:
            # 获取相册列表
            if album_name:
                album_details = self.album_manager.get_album_details(album_name)
                if not album_details:
                    self.logger.error(f"相册不存在: {album_name}")
                    return False
                albums = [album_details]
            else:
                albums_list = self.album_manager.list_albums()
                albums = []
                for album_info in albums_list:
                    album_details = self.album_manager.get_album_details(album_info['name'])
                    if album_details:
                        albums.append(album_details)
            
            if not albums:
                self.logger.warning("没有找到任何相册")
                return False
            
            # 生成 HTML 内容
            html_content = self._generate_html(
                albums, 
                album_name,
                enable_virtual_scroll,
                enable_cache
            )
            
            # 写入文件
            output_file = Path(output_path)
            output_file.write_text(html_content, encoding='utf-8')
            
            self.logger.info(f"增强版 HTML 相册页面生成成功: {output_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"生成增强版 HTML 相册页面失败: {e}")
            return False
    
    def _generate_html(
        self, 
        albums: List[Dict[str, Any]], 
        selected_album: Optional[str] = None,
        enable_virtual_scroll: bool = False,
        enable_cache: bool = True
    ) -> str:
        """生成完整的 HTML 内容"""
        
        # 计算总图片数
        total_images = sum(len(album['images']) for album in albums)
        
        # 生成相册导航栏
        album_nav = self._generate_album_nav(albums, selected_album)
        
        # 生成图片网格
        image_grid = self._generate_image_grid(albums)
        
        # 生成完整 HTML
        html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ImgBB 相册管理器 - 增强版</title>
    <link rel="stylesheet" href="static/css/gallery-enhanced.css">
</head>
<body>
    <div class="container">
        <header>
            <h1>📸 ImgBB 相册管理器 - 增强版</h1>
            <div class="stats">
                <span class="stat-item">📁 {len(albums)} 个相册</span>
                <span class="stat-item">🖼️ {total_images} 张图片</span>
            </div>
        </header>
        
        <div class="controls">
            <div class="search-box">
                <input type="text" id="searchInput" placeholder="🔍 搜索图片..." />
            </div>
            <div class="filter-box">
                <select id="albumFilter">
                    <option value="">所有相册</option>
                    {album_nav}
                </select>
            </div>
            <div class="control-buttons">
                <button class="control-btn" id="clearCacheBtn" title="清除缓存">
                    🗑️ 清除缓存
                </button>
                <button class="control-btn" id="loadAllBtn" title="加载全部">
                    ⚡ 加载全部
                </button>
            </div>
        </div>
        
        <div class="album-nav">
            <button class="album-btn active" data-album="">全部 ({total_images})</button>
            {self._generate_album_buttons(albums)}
        </div>
        
        <div id="imageGrid" class="image-grid">
            {image_grid}
        </div>
        
        <div id="noResults" class="no-results" style="display: none;">
            <p>😔 没有找到匹配的图片</p>
        </div>
    </div>
    
    <!-- 图片预览模态框 -->
    <div id="lightbox" class="lightbox">
        <span class="lightbox-close" onclick="GalleryCore.ImageModal.close()">&times;</span>
        <span class="lightbox-nav lightbox-prev" onclick="GalleryCore.ImageModal.prev()">‹</span>
        <span class="lightbox-nav lightbox-next" onclick="GalleryCore.ImageModal.next()">›</span>
        <img id="lightboxImage" class="lightbox-content">
        <div id="lightboxCaption" class="lightbox-caption"></div>
    </div>
    
    <script src="static/js/gallery-core.js"></script>
    <script>
        {self._get_javascript(enable_virtual_scroll, enable_cache)}
    </script>
</body>
</html>"""
        
        return html
    
    def _generate_album_nav(self, albums: List[Dict[str, Any]], selected_album: Optional[str] = None) -> str:
        """生成相册导航下拉选项"""
        options = []
        for album in albums:
            selected = 'selected' if album['name'] == selected_album else ''
            count = len(album['images'])
            options.append(f'<option value="{album["name"]}" {selected}>{album["name"]} ({count})</option>')
        return '\n'.join(options)
    
    def _generate_album_buttons(self, albums: List[Dict[str, Any]]) -> str:
        """生成相册按钮"""
        buttons = []
        for album in albums:
            count = len(album['images'])
            buttons.append(
                f'<button class="album-btn" data-album="{album["name"]}">'
                f'{album["name"]} ({count})</button>'
            )
        return '\n'.join(buttons)
    
    def _generate_image_grid(self, albums: List[Dict[str, Any]]) -> str:
        """生成图片网格"""
        cards = []
        for album in albums:
            for idx, image in enumerate(album['images']):
                card = self._generate_image_card(image, album['name'], idx)
                cards.append(card)
        return '\n'.join(cards)
    
    def _generate_image_card(self, image: Dict[str, Any], album_name: str, index: int) -> str:
        """生成单个图片卡片"""
        # 格式化文件大小
        size_mb = image['size'] / (1024 * 1024)
        size_str = f"{size_mb:.2f} MB"
        
        # 格式化上传时间
        uploaded_at = image['uploaded_at']
        
        return f"""
        <div class="image-card" data-album="{album_name}" data-filename="{image['file_name'].lower()}" data-index="{index}">
            <div class="image-wrapper" onclick="openImage('{image['url']}', '{image['file_name']}', {index})">
                <img data-src="{image['display_url']}" alt="{image['file_name']}" class="lazy-image">
                <div class="loading-indicator">
                    <i class="fas fa-spinner"></i>
                </div>
                <div class="image-overlay">
                    <div class="image-actions">
                        <a href="{image['url']}" download class="action-btn" title="下载图片" onclick="event.stopPropagation()">
                            ⬇️ 下载
                        </a>
                        <a href="{image['delete_url']}" target="_blank" class="action-btn delete-btn" title="删除图片" onclick="event.stopPropagation()">
                            🗑️ 删除
                        </a>
                    </div>
                </div>
            </div>
            <div class="image-info">
                <div class="image-name" title="{image['file_name']}">{image['file_name']}</div>
                <div class="image-meta">
                    <span class="album-tag">📁 {album_name}</span>
                    <span class="size-tag">💾 {size_str}</span>
                </div>
                <div class="image-date">📅 {uploaded_at}</div>
            </div>
        </div>"""
    
    def _get_javascript(self, enable_virtual_scroll: bool, enable_cache: bool) -> str:
        """获取 JavaScript 代码"""
        return f"""
        // 初始化配置
        const config = {{
            enableVirtualScroll: {str(enable_virtual_scroll).lower()},
            enableCache: {str(enable_cache).lower()}
        }};
        
        // 初始化核心模块
        const {{ LazyLoader, ImageModal, ThumbnailCache, GalleryUtils }} = window.GalleryCore;
        
        // 初始化懒加载
        LazyLoader.init();
        
        // 初始化图片模态框
        ImageModal.init();
        
        // 初始化缓存
        if (config.enableCache) {{
            ThumbnailCache.init().then(() => {{
                console.log('缓存已初始化');
            }});
        }}
        
        // 获取所有图片元素
        const imageCards = document.querySelectorAll('.image-card');
        const lazyImages = document.querySelectorAll('.lazy-image');
        const noResults = document.getElementById('noResults');
        const searchInput = document.getElementById('searchInput');
        const albumFilter = document.getElementById('albumFilter');
        const albumButtons = document.querySelectorAll('.album-btn');
        
        // 收集所有图片信息用于模态框导航
        const allImages = [];
        imageCards.forEach((card, index) => {{
            const img = card.querySelector('.lazy-image');
            allImages.push({{
                url: img.dataset.src.replace('/thumb/', '/'),
                name: card.querySelector('.image-name').textContent,
                index: index
            }});
        }});
        ImageModal.setImages(allImages);
        
        // 观察所有懒加载图片
        lazyImages.forEach(img => {{
            LazyLoader.observe(img);
        }});
        
        // 搜索和筛选功能
        function filterImages() {{
            const searchTerm = searchInput.value.toLowerCase();
            const selectedAlbum = albumFilter.value;
            let visibleCount = 0;
            
            imageCards.forEach(card => {{
                const filename = card.dataset.filename;
                const album = card.dataset.album;
                
                const matchesSearch = filename.includes(searchTerm);
                const matchesAlbum = !selectedAlbum || album === selectedAlbum;
                
                if (matchesSearch && matchesAlbum) {{
                    card.style.display = 'block';
                    visibleCount++;
                }} else {{
                    card.style.display = 'none';
                }}
            }});
            
            noResults.style.display = visibleCount === 0 ? 'block' : 'none';
        }}
        
        searchInput.addEventListener('input', GalleryUtils.debounce(filterImages, 300));
        albumFilter.addEventListener('change', function() {{
            filterImages();
            
            // 同步更新按钮状态
            albumButtons.forEach(btn => {{
                if (btn.dataset.album === this.value) {{
                    btn.classList.add('active');
                }} else {{
                    btn.classList.remove('active');
                }}
            }});
        }});
        
        // 相册按钮点击
        albumButtons.forEach(btn => {{
            btn.addEventListener('click', function() {{
                const album = this.dataset.album;
                albumFilter.value = album;
                filterImages();
                
                // 更新按钮状态
                albumButtons.forEach(b => b.classList.remove('active'));
                this.classList.add('active');
            }});
        }});
        
        // 打开图片模态框
        function openImage(imageUrl, imageName, index) {{
            ImageModal.open(imageUrl, imageName, index);
        }}
        
        // 清除缓存按钮
        document.getElementById('clearCacheBtn').addEventListener('click', async function() {{
            if (confirm('确定要清除所有缓存吗？')) {{
                await ThumbnailCache.clear();
                alert('缓存已清除！');
                location.reload();
            }}
        }});
        
        // 加载全部按钮
        document.getElementById('loadAllBtn').addEventListener('click', function() {{
            LazyLoader.loadAll();
            this.disabled = true;
            this.textContent = '⏳ 加载中...';
        }});
        
        // 删除确认
        document.querySelectorAll('.delete-btn').forEach(btn => {{
            btn.addEventListener('click', function(e) {{
                if (!confirm('确定要删除这张图片吗？此操作不可恢复！')) {{
                    e.preventDefault();
                }}
            }});
        }});
        
        console.log('增强版相册已加载');
        console.log('配置:', config);
        console.log('图片总数:', allImages.length);
        """


# 便捷函数
def generate_enhanced_album(
    album_name: Optional[str] = None,
    output_path: str = "albums_enhanced.html",
    enable_virtual_scroll: bool = False,
    enable_cache: bool = True
) -> bool:
    """
    便捷函数：生成增强版 HTML 相册
    
    参数：
        album_name: 相册名称（可选）
        output_path: 输出文件路径
        enable_virtual_scroll: 是否启用虚拟滚动
        enable_cache: 是否启用缓存
    
    返回：
        True 表示成功，False 表示失败
    """
    from album_manager_sqlalchemy import AlbumManager
    
    with AlbumManager.from_env() as album_manager:
        generator = HTMLGeneratorEnhanced(album_manager)
        
        return generator.generate_album_page(
            output_path=output_path,
            album_name=album_name,
            enable_virtual_scroll=enable_virtual_scroll,
            enable_cache=enable_cache
        )
