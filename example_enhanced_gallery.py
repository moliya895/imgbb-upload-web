"""
增强版相册生成器使用示例

演示如何使用整合了 Gallery-Viewer-HTML 核心功能的增强版生成器
"""

from html_generator_enhanced import HTMLGeneratorEnhanced, generate_enhanced_album
from album_manager_sqlalchemy import AlbumManager
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def example_1_basic():
    """示例 1: 基础使用 - 生成所有相册"""
    print("=" * 60)
    print("示例 1: 生成所有相册的增强版 HTML")
    print("=" * 60)
    
    success = generate_enhanced_album(
        output_path="albums_enhanced.html",
        enable_cache=True
    )
    
    if success:
        print("✅ 成功生成: albums_enhanced.html")
        print("📝 功能特性:")
        print("   - ✨ 懒加载图片")
        print("   - 💾 IndexedDB 缓存")
        print("   - 🖼️ 图片模态框预览")
        print("   - 🔍 搜索和筛选")
        print("   - 📱 响应式布局")
    else:
        print("❌ 生成失败")

def example_2_single_album():
    """示例 2: 生成单个相册"""
    print("\n" + "=" * 60)
    print("示例 2: 生成单个相册的增强版 HTML")
    print("=" * 60)
    
    # 首先列出所有相册
    with AlbumManager.from_env() as album_manager:
        albums = album_manager.list_albums()
        
        if not albums:
            print("❌ 没有找到任何相册")
            return
        
        # 选择第一个相册
        album_name = albums[0]['name']
        print(f"📁 选择相册: {album_name}")
    
    success = generate_enhanced_album(
        album_name=album_name,
        output_path=f"album_{album_name}_enhanced.html",
        enable_cache=True
    )
    
    if success:
        print(f"✅ 成功生成: album_{album_name}_enhanced.html")
    else:
        print("❌ 生成失败")

def example_3_with_virtual_scroll():
    """示例 3: 启用虚拟滚动（适合大量图片）"""
    print("\n" + "=" * 60)
    print("示例 3: 启用虚拟滚动（适合大量图片）")
    print("=" * 60)
    
    success = generate_enhanced_album(
        output_path="albums_virtual_scroll.html",
        enable_virtual_scroll=True,
        enable_cache=True
    )
    
    if success:
        print("✅ 成功生成: albums_virtual_scroll.html")
        print("📝 虚拟滚动已启用，适合处理大量图片")
    else:
        print("❌ 生成失败")

def example_4_custom_generator():
    """示例 4: 使用自定义生成器"""
    print("\n" + "=" * 60)
    print("示例 4: 使用自定义生成器类")
    print("=" * 60)
    
    # 使用上下文管理器
    with AlbumManager.from_env() as album_manager:
        # 创建增强版生成器
        generator = HTMLGeneratorEnhanced(album_manager)
        
        # 生成 HTML
        success = generator.generate_album_page(
            output_path="albums_custom.html",
            enable_virtual_scroll=False,
            enable_cache=True
        )
        
        if success:
            print("✅ 成功生成: albums_custom.html")
        else:
            print("❌ 生成失败")

def example_5_compare_versions():
    """示例 5: 对比原版和增强版"""
    print("\n" + "=" * 60)
    print("示例 5: 生成原版和增强版进行对比")
    print("=" * 60)
    
    from html_generator import HTMLGenerator
    
    with AlbumManager.from_env() as album_manager:
        # 生成原版
        print("📝 生成原版 HTML...")
        original_generator = HTMLGenerator(album_manager)
        success1 = original_generator.generate_album_page("albums_original.html")
        
        # 生成增强版
        print("📝 生成增强版 HTML...")
        enhanced_generator = HTMLGeneratorEnhanced(album_manager)
        success2 = enhanced_generator.generate_album_page("albums_enhanced_compare.html")
        
        if success1 and success2:
            print("\n✅ 两个版本都生成成功！")
            print("\n📊 功能对比:")
            print("┌─────────────────────┬──────────┬──────────┐")
            print("│ 功能                │ 原版     │ 增强版   │")
            print("├─────────────────────┼──────────┼──────────┤")
            print("│ 基础图片展示        │ ✅       │ ✅       │")
            print("│ 搜索和筛选          │ ✅       │ ✅       │")
            print("│ 响应式布局          │ ✅       │ ✅       │")
            print("│ 懒加载              │ ✅       │ ✅       │")
            print("│ IndexedDB 缓存      │ ❌       │ ✅       │")
            print("│ 虚拟滚动            │ ❌       │ ✅       │")
            print("│ 图片模态框导航      │ ❌       │ ✅       │")
            print("│ 缓存管理            │ ❌       │ ✅       │")
            print("└─────────────────────┴──────────┴──────────┘")
            print("\n📁 生成的文件:")
            print("   - albums_original.html (原版)")
            print("   - albums_enhanced_compare.html (增强版)")
        else:
            print("❌ 生成失败")

def main():
    """主函数 - 运行所有示例"""
    print("\n" + "=" * 60)
    print("🎨 ImgBB 增强版相册生成器 - 使用示例")
    print("=" * 60)
    print("\n本示例演示如何使用整合了 Gallery-Viewer-HTML 核心功能的增强版生成器\n")
    
    # 运行所有示例
    example_1_basic()
    example_2_single_album()
    example_3_with_virtual_scroll()
    example_4_custom_generator()
    example_5_compare_versions()
    
    print("\n" + "=" * 60)
    print("✅ 所有示例运行完成！")
    print("=" * 60)
    print("\n💡 提示:")
    print("   - 在浏览器中打开生成的 HTML 文件查看效果")
    print("   - 增强版支持 IndexedDB 缓存，第二次打开会更快")
    print("   - 使用浏览器开发者工具查看缓存情况")
    print("   - 对于大量图片，建议启用虚拟滚动")

if __name__ == "__main__":
    main()
