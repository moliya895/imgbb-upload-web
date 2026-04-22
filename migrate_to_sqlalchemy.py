"""
数据迁移脚本：从旧版本迁移到 SQLAlchemy

将现有的 SQLite 数据库数据迁移到新的 SQLAlchemy 版本。
"""

import sqlite3
import sys
from pathlib import Path
from album_manager_sqlalchemy import AlbumManager
from models import Album, Image

def migrate_data(old_db_path: str = "imgbb_albums.db", new_db_url: str = "sqlite:///imgbb_albums_new.db"):
    """
    迁移数据从旧数据库到新数据库
    
    参数：
        old_db_path: 旧数据库文件路径
        new_db_url: 新数据库连接 URL
    """
    print(f"📊 开始数据迁移...")
    print(f"  源数据库: {old_db_path}")
    print(f"  目标数据库: {new_db_url}")
    
    # 检查旧数据库是否存在
    if not Path(old_db_path).exists():
        print(f"❌ 旧数据库文件不存在: {old_db_path}")
        return False
    
    try:
        # 连接旧数据库
        old_conn = sqlite3.connect(old_db_path)
        old_conn.row_factory = sqlite3.Row
        old_cursor = old_conn.cursor()
        
        # 创建新数据库管理器
        manager = AlbumManager(database_url=new_db_url)
        manager.initialize_database()
        
        # 查询旧数据库中的相册
        old_cursor.execute("SELECT * FROM albums ORDER BY id")
        old_albums = old_cursor.fetchall()
        
        print(f"\n📁 找到 {len(old_albums)} 个相册")
        
        # 迁移数据
        with manager as mgr:
            album_id_mapping = {}  # 旧 ID -> 新 ID 的映射
            
            # 迁移相册
            for old_album in old_albums:
                album_name = old_album['name']
                print(f"  迁移相册: {album_name}")
                
                # 创建新相册
                new_album = Album(
                    name=album_name,
                    created_at=old_album['created_at'],
                    updated_at=old_album['updated_at']
                )
                mgr.session.add(new_album)
                mgr.session.flush()
                
                album_id_mapping[old_album['id']] = new_album.id
            
            # 查询旧数据库中的图片
            old_cursor.execute("SELECT * FROM images ORDER BY id")
            old_images = old_cursor.fetchall()
            
            print(f"\n🖼️  找到 {len(old_images)} 张图片")
            
            # 迁移图片
            for old_image in old_images:
                old_album_id = old_image['album_id']
                new_album_id = album_id_mapping.get(old_album_id)
                
                if not new_album_id:
                    print(f"  ⚠️  跳过图片（相册不存在）: {old_image['file_name']}")
                    continue
                
                # 创建新图片记录
                new_image = Image(
                    album_id=new_album_id,
                    file_name=old_image['file_name'],
                    file_path=old_image['file_path'],
                    url=old_image['url'],
                    display_url=old_image['display_url'],
                    delete_url=old_image['delete_url'],
                    size=old_image['size'],
                    uploaded_at=old_image['uploaded_at']
                )
                mgr.session.add(new_image)
            
            mgr.session.commit()
        
        # 关闭旧数据库连接
        old_conn.close()
        
        print(f"\n✅ 数据迁移完成！")
        print(f"  迁移了 {len(old_albums)} 个相册")
        print(f"  迁移了 {len(old_images)} 张图片")
        
        return True
        
    except Exception as e:
        print(f"\n❌ 数据迁移失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数"""
    print("=" * 60)
    print("数据迁移工具：SQLite -> SQLAlchemy")
    print("=" * 60)
    
    # 默认参数
    old_db = "imgbb_albums.db"
    new_db = "sqlite:///imgbb_albums_new.db"
    
    # 检查命令行参数
    if len(sys.argv) > 1:
        old_db = sys.argv[1]
    if len(sys.argv) > 2:
        new_db = sys.argv[2]
    
    # 执行迁移
    success = migrate_data(old_db, new_db)
    
    if success:
        print("\n💡 提示:")
        print("  1. 请验证新数据库中的数据是否正确")
        print("  2. 备份旧数据库文件")
        print("  3. 将新数据库重命名为 imgbb_albums.db")
        print("  4. 更新代码以使用新的 AlbumManager")
        return 0
    else:
        return 1


if __name__ == "__main__":
    exit(main())
