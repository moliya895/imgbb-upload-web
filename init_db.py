"""
数据库初始化脚本

用于初始化 SQLite 或 MySQL 数据库表结构。
根据 .env 文件中的配置自动选择数据库类型。
"""

from album_manager_sqlalchemy import AlbumManager
from dotenv import load_dotenv
import os

def main():
    # 加载环境变量
    load_dotenv()
    
    # 获取数据库类型
    db_type = os.getenv('DB_TYPE', 'sqlite')
    database_url = os.getenv('DATABASE_URL')
    
    print(f"📊 正在初始化 {db_type.upper()} 数据库...")
    
    try:
        # 创建数据库管理器并初始化
        manager = AlbumManager.from_env()
        manager.initialize_database()
        
        # 使用上下文管理器获取统计信息
        with AlbumManager.from_env() as manager_ctx:
            stats = manager_ctx.get_statistics()
            
            print("\n✅ 数据库初始化成功！")
            print(f"\n📈 数据库统计:")
            print(f"  - 数据库类型: {db_type.upper()}")
            print(f"  - 相册数量: {stats['total_albums']}")
            print(f"  - 图片数量: {stats['total_images']}")
            
            if db_type == 'sqlite':
                db_path = os.getenv('DB_PATH', 'imgbb_albums.db')
                print(f"  - 数据库文件: {db_path}")
                print(f"  - 文件大小: {stats['db_file_size'] / 1024:.2f} KB")
            else:
                db_host = os.getenv('DB_HOST', 'localhost')
                db_port = os.getenv('DB_PORT', '3306' if db_type == 'mysql' else '5432')
                db_name = os.getenv('DB_NAME', 'imgbb_albums')
                print(f"  - 数据库主机: {db_host}:{db_port}")
                print(f"  - 数据库名称: {db_name}")
            
    except Exception as e:
        print(f"\n❌ 数据库初始化失败: {e}")
        print("\n请检查:")
        print("  1. .env 文件配置是否正确")
        print("  2. MySQL 服务是否运行（如果使用 MySQL）")
        print("  3. 数据库用户权限是否正确")
        print("  4. 数据库是否已创建")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
