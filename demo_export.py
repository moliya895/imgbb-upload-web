"""
导出模块演示

演示如何使用 ExportModule 导出相册信息。
"""

import logging
from album_manager import AlbumManager
from export_module import ExportModule


# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)


def main():
    """演示导出功能"""
    
    # 使用默认数据库
    db_path = "imgbb_albums.db"
    
    print("ImgBB 相册导出演示")
    print("=" * 50)
    
    try:
        with AlbumManager(db_path) as manager:
            # 创建导出模块
            export_module = ExportModule(manager)
            
            # 获取相册列表
            albums = manager.list_albums()
            
            if not albums:
                print("\n数据库中没有相册数据。")
                print("请先使用批量上传器上传一些图片。")
                return
            
            print(f"\n找到 {len(albums)} 个相册：")
            for album in albums:
                print(f"  - {album['name']} ({album['image_count']} 张图片)")
            
            # 导出所有相册为 JSON
            print("\n正在导出所有相册为 JSON...")
            json_file = "albums_export.json"
            if export_module.export_to_json(json_file):
                print(f"✓ JSON 导出成功")
            else:
                print(f"✗ JSON 导出失败")
            
            # 导出所有相册为 Markdown
            print("\n正在导出所有相册为 Markdown...")
            md_file = "albums_export.md"
            if export_module.export_to_markdown(md_file):
                print(f"✓ Markdown 导出成功")
            else:
                print(f"✗ Markdown 导出失败")
            
            # 如果有相册，演示导出单个相册
            if albums:
                first_album = albums[0]['name']
                print(f"\n正在导出单个相册 '{first_album}' 为 JSON...")
                single_json = f"album_{first_album}.json"
                if export_module.export_to_json(single_json, album_name=first_album):
                    print(f"✓ 单个相册 JSON 导出成功")
                else:
                    print(f"✗ 单个相册 JSON 导出失败")
            
            print("\n" + "=" * 50)
            print("导出完成！请查看生成的文件。")
            
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
