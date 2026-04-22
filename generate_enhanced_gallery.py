#!/usr/bin/env python3
"""
生成增强版 HTML 相册

使用 Gallery-Viewer-HTML 的核心功能生成高性能相册页面
"""

import logging
from album_manager_sqlalchemy import AlbumManager
from html_generator import HTMLGenerator

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def main():
    """主函数"""
    logger = logging.getLogger(__name__)
    
    try:
        # 使用上下文管理器初始化相册管理器（从环境变量读取配置）
        logger.info("初始化相册管理器...")
        with AlbumManager.from_env() as album_manager:
            # 初始化 HTML 生成器
            logger.info("初始化 HTML 生成器...")
            html_generator = HTMLGenerator(album_manager)
            
            # 只生成增强版 HTML
            logger.info("生成增强版 HTML 相册...")
            success = html_generator.generate_album_page(
                output_path="albums.html",
                enable_gallery_viewer=True  # 启用增强功能
            )
            
            if success:
                logger.info("✅ 增强版 HTML 相册生成成功: albums.html")
                logger.info("增强功能包括:")
                logger.info("  - IndexedDB 缩略图缓存")
                logger.info("  - 智能懒加载")
                logger.info("  - 增强的图片预览（缩放、拖拽）")
                logger.info("  - 键盘导航支持")
                logger.info("  - 相册树形导航")
            else:
                logger.error("❌ 生成失败")
                return 1
        
        return 0
        
    except Exception as e:
        logger.error(f"发生错误: {e}", exc_info=True)
        return 1

if __name__ == "__main__":
    exit(main())
