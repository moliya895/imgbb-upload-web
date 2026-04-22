#!/usr/bin/env python3
"""
将数据从 SQLite 迁移到 MySQL

使用方法：
    python migrate_sqlite_to_mysql.py
"""

import os
from dotenv import load_dotenv
from album_manager_sqlalchemy import AlbumManager
from colorama import init, Fore, Style

init(autoreset=True)

def migrate_data():
    """迁移数据从 SQLite 到 MySQL"""
    print(f"{Fore.CYAN}{'='*60}")
    print(f"{Fore.CYAN}数据迁移：SQLite → MySQL")
    print(f"{Fore.CYAN}{'='*60}\n")
    
    # SQLite 配置
    sqlite_url = "sqlite:///imgbb_albums.db"
    
    # MySQL 配置（从 .env.mysql 读取）
    load_dotenv('.env.mysql')
    mysql_host = os.getenv('DB_HOST', 'localhost')
    mysql_port = os.getenv('DB_PORT', '3306')
    mysql_db = os.getenv('DB_NAME', 'imgbb_albums')
    mysql_user = os.getenv('DB_USER', 'root')
    mysql_password = os.getenv('DB_PASSWORD', '')
    
    mysql_url = f"mysql+pymysql://{mysql_user}:{mysql_password}@{mysql_host}:{mysql_port}/{mysql_db}?charset=utf8mb4"
    
    print(f"{Fore.YELLOW}📋 源数据库 (SQLite):")
    print(f"   {sqlite_url}\n")
    
    print(f"{Fore.YELLOW}📋 目标数据库 (MySQL):")
    safe_url = mysql_url.replace(mysql_password, '*' * len(mysql_password)) if mysql_password else mysql_url
    print(f"   {safe_url}\n")
    
    try:
        # 连接 SQLite
        print(f"{Fore.CYAN}🔄 正在读取 SQLite 数据...")
        with AlbumManager(database_url=sqlite_url) as sqlite_manager:
            # 获取所有相册
            albums = sqlite_manager.list_albums()
            
            if not albums:
                print(f"{Fore.YELLOW}⚠️  SQLite 数据库中没有数据")
                return False
            
            print(f"{Fore.GREEN}✅ 找到 {len(albums)} 个相册\n")
            
            # 连接 MySQL
            print(f"{Fore.CYAN}🔄 正在连接 MySQL...")
            mysql_manager = AlbumManager(database_url=mysql_url)
            
            # 初始化 MySQL 数据库
            print(f"{Fore.CYAN}🔄 正在初始化 MySQL 数据库...")
            mysql_manager.initialize_database()
            
            with mysql_manager as mysql_ctx:
                # 迁移每个相册
                for album_info in albums:
                    album_name = album_info['name']
                    print(f"{Fore.CYAN}📁 正在迁移相册: {album_name}")
                    
                    # 获取相册详情
                    album_details = sqlite_manager.get_album_details(album_name)
                    
                    if not album_details:
                        print(f"{Fore.RED}   ❌ 无法获取相册详情")
                        continue
                    
                    # 创建相册
                    album_id = mysql_ctx.create_album(album_name)
                    
                    # 迁移图片
                    images = album_details['images']
                    print(f"{Fore.CYAN}   正在迁移 {len(images)} 张图片...")
                    
                    for image in images:
                        mysql_ctx.add_image(
                            album_name=album_name,
                            file_name=image['file_name'],
                            file_path=image.get('file_path', ''),
                            url=image['url'],
                            display_url=image['display_url'],
                            delete_url=image['delete_url'],
                            size=image['size']
                        )
                    
                    print(f"{Fore.GREEN}   ✅ 完成\n")
                
                # 显示统计
                stats = mysql_ctx.get_statistics()
                
                print(f"{Fore.GREEN}{'='*60}")
                print(f"{Fore.GREEN}✅ 迁移完成！")
                print(f"{Fore.GREEN}{'='*60}")
                print(f"{Fore.GREEN}📊 MySQL 数据库统计:")
                print(f"   相册总数: {stats['total_albums']}")
                print(f"   图片总数: {stats['total_images']}")
                if 'total_size_mb' in stats:
                    print(f"   图片总大小: {stats['total_size_mb']:.2f} MB")
                print(f"{Fore.GREEN}{'='*60}\n")
                
                print(f"{Fore.YELLOW}💡 提示:")
                print(f"   1. 数据已成功迁移到 MySQL")
                print(f"   2. 如需使用 MySQL，修改 .env 文件:")
                print(f"      DB_TYPE=mysql")
                print(f"      DB_PASSWORD=ruoyi123")
                print(f"   3. SQLite 数据库文件保持不变，可以继续使用")
                
                return True
                
    except Exception as e:
        print(f"{Fore.RED}❌ 迁移失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = migrate_data()
    exit(0 if success else 1)
