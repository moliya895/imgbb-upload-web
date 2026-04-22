"""
ImgBB 相册管理器

提供数据库管理功能（支持 SQLite 和 MySQL），用于维护相册和图片的映射关系。
"""

import sqlite3
import logging
import os
from typing import Optional, List, Dict, Any, Union
from pathlib import Path
from datetime import datetime

# 尝试导入 pymysql
try:
    import pymysql
    pymysql.install_as_MySQLdb()
    MYSQL_AVAILABLE = True
except ImportError:
    MYSQL_AVAILABLE = False


class AlbumManager:
    """相册管理器，负责管理相册和图片的映射关系（支持 SQLite 和 MySQL）"""
    
    def __init__(
        self,
        db_path: str = "imgbb_albums.db",
        db_type: str = "sqlite",
        host: str = "localhost",
        port: int = 3306,
        database: str = "imgbb_albums",
        user: str = "root",
        password: str = ""
    ):
        """
        初始化相册管理器
        
        参数：
            db_path: SQLite 数据库文件路径（仅 SQLite 使用）
            db_type: 数据库类型，'sqlite' 或 'mysql'
            host: MySQL 主机地址（仅 MySQL 使用）
            port: MySQL 端口（仅 MySQL 使用）
            database: MySQL 数据库名称（仅 MySQL 使用）
            user: MySQL 用户名（仅 MySQL 使用）
            password: MySQL 密码（仅 MySQL 使用）
        """
        self.db_type = db_type.lower()
        self.db_path = db_path
        self.host = host
        self.port = port
        self.database = database
        self.user = user
        self.password = password
        self.connection: Optional[Union[sqlite3.Connection, Any]] = None
        self.logger = logging.getLogger(__name__)
        
        # 验证数据库类型
        if self.db_type not in ['sqlite', 'mysql']:
            raise ValueError(f"不支持的数据库类型: {self.db_type}")
        
        # 检查 MySQL 支持
        if self.db_type == 'mysql' and not MYSQL_AVAILABLE:
            raise ImportError("MySQL 支持需要安装 pymysql: pip install pymysql")
        
        # 确保 SQLite 数据库目录存在
        if self.db_type == 'sqlite':
            db_dir = Path(db_path).parent
            if db_dir != Path('.'):
                db_dir.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def from_env(cls) -> 'AlbumManager':
        """
        从环境变量创建 AlbumManager 实例
        
        环境变量：
            DB_TYPE: 数据库类型（sqlite 或 mysql），默认 sqlite
            DB_PATH: SQLite 数据库路径，默认 imgbb_albums.db
            DB_HOST: MySQL 主机，默认 localhost
            DB_PORT: MySQL 端口，默认 3306
            DB_NAME: MySQL 数据库名，默认 imgbb_albums
            DB_USER: MySQL 用户名，默认 root
            DB_PASSWORD: MySQL 密码，默认空
        
        返回：
            AlbumManager 实例
        """
        db_type = os.getenv('DB_TYPE', 'sqlite')
        
        if db_type == 'sqlite':
            return cls(
                db_path=os.getenv('DB_PATH', 'imgbb_albums.db'),
                db_type='sqlite'
            )
        else:
            return cls(
                db_type='mysql',
                host=os.getenv('DB_HOST', 'localhost'),
                port=int(os.getenv('DB_PORT', '3306')),
                database=os.getenv('DB_NAME', 'imgbb_albums'),
                user=os.getenv('DB_USER', 'root'),
                password=os.getenv('DB_PASSWORD', '')
            )
    
    def __enter__(self):
        """
        上下文管理器入口，建立数据库连接
        
        返回：
            AlbumManager 实例
        """
        if self.db_type == 'sqlite':
            self.connection = sqlite3.connect(self.db_path)
            # 启用外键约束
            self.connection.execute("PRAGMA foreign_keys = ON")
            # 设置 Row 工厂，使查询结果可以通过列名访问
            self.connection.row_factory = sqlite3.Row
            self.logger.info(f"SQLite 数据库连接已建立: {self.db_path}")
        else:  # mysql
            self.connection = pymysql.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                database=self.database,
                charset='utf8mb4',
                cursorclass=pymysql.cursors.DictCursor
            )
            self.logger.info(f"MySQL 数据库连接已建立: {self.host}:{self.port}/{self.database}")
        
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        上下文管理器退出，关闭数据库连接
        
        参数：
            exc_type: 异常类型
            exc_val: 异常值
            exc_tb: 异常追踪信息
        """
        if self.connection:
            self.connection.close()
            self.logger.info("数据库连接已关闭")
        return False

    def initialize_database(self) -> None:
        """
        初始化数据库，创建表和索引
        
        创建 albums 和 images 表，以及必要的索引和外键约束。
        如果表已存在，则不会重复创建。
        """
        if not self.connection:
            raise RuntimeError("数据库连接未建立，请使用上下文管理器")
        
        cursor = self.connection.cursor()
        
        try:
            if self.db_type == 'sqlite':
                self._initialize_sqlite(cursor)
            else:
                self._initialize_mysql(cursor)
            
            # 提交事务
            self.connection.commit()
            self.logger.info("数据库初始化完成")
            
        except Exception as e:
            self.logger.error(f"数据库初始化失败: {e}")
            self.connection.rollback()
            raise
        finally:
            cursor.close()
    
    def _initialize_sqlite(self, cursor) -> None:
        """初始化 SQLite 数据库"""
        # 创建 albums 表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS albums (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        self.logger.info("albums 表创建成功")
        
        # 创建 albums 表的索引
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_albums_name 
            ON albums(name)
        """)
        self.logger.info("albums.name 索引创建成功")
        
        # 创建 images 表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS images (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                album_id INTEGER NOT NULL,
                file_name TEXT NOT NULL,
                file_path TEXT NOT NULL UNIQUE,
                url TEXT NOT NULL,
                display_url TEXT NOT NULL,
                delete_url TEXT NOT NULL,
                size INTEGER NOT NULL,
                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (album_id) REFERENCES albums(id) ON DELETE CASCADE
            )
        """)
        self.logger.info("images 表创建成功")
        
        # 创建 images 表的索引
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_images_album_id 
            ON images(album_id)
        """)
        self.logger.info("images.album_id 索引创建成功")
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_images_file_path 
            ON images(file_path)
        """)
        self.logger.info("images.file_path 索引创建成功")
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_images_file_name 
            ON images(file_name)
        """)
        self.logger.info("images.file_name 索引创建成功")
    
    def _initialize_mysql(self, cursor) -> None:
        """初始化 MySQL 数据库"""
        # 创建 albums 表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS albums (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                INDEX idx_albums_name (name)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)
        self.logger.info("albums 表创建成功")
        
        # 创建 images 表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS images (
                id INT AUTO_INCREMENT PRIMARY KEY,
                album_id INT NOT NULL,
                file_name VARCHAR(500) NOT NULL,
                file_path VARCHAR(1000) NOT NULL UNIQUE,
                url VARCHAR(500) NOT NULL,
                display_url VARCHAR(500) NOT NULL,
                delete_url VARCHAR(500) NOT NULL,
                size BIGINT NOT NULL,
                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (album_id) REFERENCES albums(id) ON DELETE CASCADE,
                INDEX idx_images_album_id (album_id),
                INDEX idx_images_file_path (file_path),
                INDEX idx_images_file_name (file_name)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)
        self.logger.info("images 表创建成功")

    def _get_last_insert_id(self, cursor) -> int:
        """获取最后插入的 ID"""
        if self.db_type == 'sqlite':
            return cursor.lastrowid
        else:
            return cursor.lastrowid
    
    def _dict_from_row(self, row) -> Dict[str, Any]:
        """将数据库行转换为字典"""
        if self.db_type == 'sqlite':
            return dict(row)
        else:
            return row
    
    def create_album(self, name: str) -> int:
        """
        创建新相册
        
        参数：
            name: 相册名称
        
        返回：
            相册 ID
        
        异常：
            RuntimeError: 数据库连接未建立
            Exception: 相册名称已存在
        """
        if not self.connection:
            raise RuntimeError("数据库连接未建立，请使用上下文管理器")
        
        cursor = self.connection.cursor()
        
        try:
            cursor.execute(
                "INSERT INTO albums (name) VALUES (%s)" if self.db_type == 'mysql' else "INSERT INTO albums (name) VALUES (?)",
                (name,)
            )
            self.connection.commit()
            album_id = self._get_last_insert_id(cursor)
            self.logger.info(f"相册创建成功: {name} (ID: {album_id})")
            return album_id
            
        except Exception as e:
            self.logger.error(f"相册创建失败，名称可能已存在: {name}")
            self.connection.rollback()
            raise Exception(f"相册名称已存在: {name}") from e
        finally:
            cursor.close()
    
    def get_or_create_album(self, name: str) -> int:
        """
        获取或创建相册
        
        如果相册已存在，返回现有相册的 ID；否则创建新相册并返回 ID。
        
        参数：
            name: 相册名称
        
        返回：
            相册 ID
        
        异常：
            RuntimeError: 数据库连接未建立
        """
        if not self.connection:
            raise RuntimeError("数据库连接未建立，请使用上下文管理器")
        
        cursor = self.connection.cursor()
        
        try:
            # 先尝试查询相册是否存在
            cursor.execute(
                "SELECT id FROM albums WHERE name = ?",
                (name,)
            )
            result = cursor.fetchone()
            
            if result:
                album_id = result['id']
                self.logger.info(f"相册已存在: {name} (ID: {album_id})")
                return album_id
            
            # 相册不存在，创建新相册
            cursor.execute(
                "INSERT INTO albums (name) VALUES (?)",
                (name,)
            )
            self.connection.commit()
            album_id = cursor.lastrowid
            self.logger.info(f"相册创建成功: {name} (ID: {album_id})")
            return album_id
            
        except sqlite3.Error as e:
            self.logger.error(f"获取或创建相册失败: {e}")
            self.connection.rollback()
            raise
        finally:
            cursor.close()
    
    def list_albums(self, search: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        列出所有相册，支持模糊搜索
        
        参数：
            search: 可选的搜索关键词，用于模糊匹配相册名称
        
        返回：
            相册列表，每个相册包含 id、name、image_count、created_at、updated_at
        
        异常：
            RuntimeError: 数据库连接未建立
        """
        if not self.connection:
            raise RuntimeError("数据库连接未建立，请使用上下文管理器")
        
        cursor = self.connection.cursor()
        
        try:
            # 构建查询语句
            if search:
                query = """
                    SELECT 
                        a.id,
                        a.name,
                        a.created_at,
                        a.updated_at,
                        COUNT(i.id) as image_count
                    FROM albums a
                    LEFT JOIN images i ON a.id = i.album_id
                    WHERE a.name LIKE ?
                    GROUP BY a.id
                    ORDER BY a.name
                """
                cursor.execute(query, (f"%{search}%",))
            else:
                query = """
                    SELECT 
                        a.id,
                        a.name,
                        a.created_at,
                        a.updated_at,
                        COUNT(i.id) as image_count
                    FROM albums a
                    LEFT JOIN images i ON a.id = i.album_id
                    GROUP BY a.id
                    ORDER BY a.name
                """
                cursor.execute(query)
            
            # 获取所有结果
            rows = cursor.fetchall()
            
            # 转换为字典列表
            albums = []
            for row in rows:
                albums.append({
                    'id': row['id'],
                    'name': row['name'],
                    'image_count': row['image_count'],
                    'created_at': row['created_at'],
                    'updated_at': row['updated_at']
                })
            
            self.logger.info(f"查询到 {len(albums)} 个相册")
            return albums
            
        except sqlite3.Error as e:
            self.logger.error(f"查询相册列表失败: {e}")
            raise
        finally:
            cursor.close()
    
    def get_album_details(self, album_name: str) -> Optional[Dict[str, Any]]:
        """
        获取相册详细信息，包含该相册的所有图片
        
        参数：
            album_name: 相册名称
        
        返回：
            相册详细信息字典，包含 id、name、created_at、updated_at、images 列表
            如果相册不存在，返回 None
        
        异常：
            RuntimeError: 数据库连接未建立
        """
        if not self.connection:
            raise RuntimeError("数据库连接未建立，请使用上下文管理器")
        
        cursor = self.connection.cursor()
        
        try:
            # 查询相册基本信息
            cursor.execute(
                "SELECT id, name, created_at, updated_at FROM albums WHERE name = ?",
                (album_name,)
            )
            album_row = cursor.fetchone()
            
            if not album_row:
                self.logger.warning(f"相册不存在: {album_name}")
                return None
            
            # 构建相册信息字典
            album = {
                'id': album_row['id'],
                'name': album_row['name'],
                'created_at': album_row['created_at'],
                'updated_at': album_row['updated_at'],
                'images': []
            }
            
            # 查询该相册的所有图片
            cursor.execute(
                """
                SELECT 
                    id, file_name, file_path, url, display_url, 
                    delete_url, size, uploaded_at
                FROM images
                WHERE album_id = ?
                ORDER BY uploaded_at DESC
                """,
                (album_row['id'],)
            )
            
            image_rows = cursor.fetchall()
            
            # 添加图片信息到相册
            for img_row in image_rows:
                album['images'].append({
                    'id': img_row['id'],
                    'file_name': img_row['file_name'],
                    'file_path': img_row['file_path'],
                    'url': img_row['url'],
                    'display_url': img_row['display_url'],
                    'delete_url': img_row['delete_url'],
                    'size': img_row['size'],
                    'uploaded_at': img_row['uploaded_at']
                })
            
            self.logger.info(f"查询相册详情成功: {album_name}, 包含 {len(album['images'])} 张图片")
            return album
            
        except sqlite3.Error as e:
            self.logger.error(f"查询相册详情失败: {e}")
            raise
        finally:
            cursor.close()

    def add_image(
        self,
        album_name: str,
        file_name: str,
        file_path: str,
        url: str,
        display_url: str,
        delete_url: str,
        size: int
    ) -> bool:
        """
        添加图片记录到数据库
        
        如果相册不存在，会自动创建相册。
        
        参数：
            album_name: 相册名称
            file_name: 文件名
            file_path: 本地文件路径
            url: ImgBB 图片 URL
            display_url: ImgBB 展示页面 URL
            delete_url: ImgBB 删除 URL
            size: 文件大小（字节）
        
        返回：
            True 表示添加成功，False 表示失败
        
        异常：
            RuntimeError: 数据库连接未建立
        """
        if not self.connection:
            raise RuntimeError("数据库连接未建立，请使用上下文管理器")
        
        cursor = self.connection.cursor()
        
        try:
            # 获取或创建相册
            album_id = self.get_or_create_album(album_name)
            
            # 插入图片记录
            cursor.execute(
                """
                INSERT INTO images 
                (album_id, file_name, file_path, url, display_url, delete_url, size)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (album_id, file_name, file_path, url, display_url, delete_url, size)
            )
            
            # 更新相册的 updated_at 时间
            cursor.execute(
                "UPDATE albums SET updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (album_id,)
            )
            
            self.connection.commit()
            self.logger.info(f"图片记录添加成功: {file_name} -> {album_name}")
            return True
            
        except sqlite3.IntegrityError as e:
            self.logger.error(f"图片记录添加失败，文件路径已存在: {file_path}")
            self.connection.rollback()
            return False
        except sqlite3.Error as e:
            self.logger.error(f"图片记录添加失败: {e}")
            self.connection.rollback()
            return False
        finally:
            cursor.close()
    
    def list_images(
        self,
        album_name: Optional[str] = None,
        search: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        page: int = 1,
        page_size: int = 50
    ) -> List[Dict[str, Any]]:
        """
        列出图片，支持多种过滤条件和分页
        
        参数：
            album_name: 可选的相册名称过滤
            search: 可选的文件名搜索关键词（模糊匹配）
            start_date: 可选的开始日期（格式：YYYY-MM-DD）
            end_date: 可选的结束日期（格式：YYYY-MM-DD）
            page: 页码，从 1 开始
            page_size: 每页记录数，默认 50
        
        返回：
            图片列表，每个图片包含完整信息和所属相册名称
        
        异常：
            RuntimeError: 数据库连接未建立
        """
        if not self.connection:
            raise RuntimeError("数据库连接未建立，请使用上下文管理器")
        
        cursor = self.connection.cursor()
        
        try:
            # 构建查询语句
            query = """
                SELECT 
                    i.id,
                    i.album_id,
                    a.name as album_name,
                    i.file_name,
                    i.file_path,
                    i.url,
                    i.display_url,
                    i.delete_url,
                    i.size,
                    i.uploaded_at
                FROM images i
                JOIN albums a ON i.album_id = a.id
                WHERE 1=1
            """
            params = []
            
            # 添加相册过滤
            if album_name:
                query += " AND a.name = ?"
                params.append(album_name)
            
            # 添加文件名搜索
            if search:
                query += " AND i.file_name LIKE ?"
                params.append(f"%{search}%")
            
            # 添加时间范围过滤
            if start_date:
                query += " AND DATE(i.uploaded_at) >= ?"
                params.append(start_date)
            
            if end_date:
                query += " AND DATE(i.uploaded_at) <= ?"
                params.append(end_date)
            
            # 添加排序
            query += " ORDER BY i.uploaded_at DESC"
            
            # 添加分页
            offset = (page - 1) * page_size
            query += " LIMIT ? OFFSET ?"
            params.extend([page_size, offset])
            
            # 执行查询
            cursor.execute(query, params)
            rows = cursor.fetchall()
            
            # 转换为字典列表
            images = []
            for row in rows:
                images.append({
                    'id': row['id'],
                    'album_id': row['album_id'],
                    'album_name': row['album_name'],
                    'file_name': row['file_name'],
                    'file_path': row['file_path'],
                    'url': row['url'],
                    'display_url': row['display_url'],
                    'delete_url': row['delete_url'],
                    'size': row['size'],
                    'uploaded_at': row['uploaded_at']
                })
            
            self.logger.info(f"查询到 {len(images)} 张图片 (第 {page} 页)")
            return images
            
        except sqlite3.Error as e:
            self.logger.error(f"查询图片列表失败: {e}")
            raise
        finally:
            cursor.close()
    
    def delete_image(self, image_id: int) -> bool:
        """
        删除单个图片记录
        
        参数：
            image_id: 图片 ID
        
        返回：
            True 表示删除成功，False 表示图片不存在或删除失败
        
        异常：
            RuntimeError: 数据库连接未建立
        """
        if not self.connection:
            raise RuntimeError("数据库连接未建立，请使用上下文管理器")
        
        cursor = self.connection.cursor()
        
        try:
            # 先查询图片是否存在，并获取相册 ID
            cursor.execute(
                "SELECT album_id, file_name FROM images WHERE id = ?",
                (image_id,)
            )
            result = cursor.fetchone()
            
            if not result:
                self.logger.warning(f"图片不存在: ID {image_id}")
                return False
            
            album_id = result['album_id']
            file_name = result['file_name']
            
            # 删除图片记录
            cursor.execute("DELETE FROM images WHERE id = ?", (image_id,))
            
            # 更新相册的 updated_at 时间
            cursor.execute(
                "UPDATE albums SET updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (album_id,)
            )
            
            self.connection.commit()
            self.logger.info(f"图片记录删除成功: {file_name} (ID: {image_id})")
            return True
            
        except sqlite3.Error as e:
            self.logger.error(f"图片记录删除失败: {e}")
            self.connection.rollback()
            return False
        finally:
            cursor.close()
    
    def delete_album(self, album_name: str) -> bool:
        """
        删除相册及其所有图片记录
        
        由于设置了外键级联删除（ON DELETE CASCADE），删除相册时会自动删除该相册下的所有图片记录。
        
        参数：
            album_name: 相册名称
        
        返回：
            True 表示删除成功，False 表示相册不存在或删除失败
        
        异常：
            RuntimeError: 数据库连接未建立
        """
        if not self.connection:
            raise RuntimeError("数据库连接未建立，请使用上下文管理器")
        
        cursor = self.connection.cursor()
        
        try:
            # 先查询相册是否存在，并获取图片数量
            cursor.execute(
                """
                SELECT a.id, a.name, COUNT(i.id) as image_count
                FROM albums a
                LEFT JOIN images i ON a.id = i.album_id
                WHERE a.name = ?
                GROUP BY a.id
                """,
                (album_name,)
            )
            result = cursor.fetchone()
            
            if not result:
                self.logger.warning(f"相册不存在: {album_name}")
                return False
            
            album_id = result['id']
            image_count = result['image_count']
            
            # 删除相册（级联删除会自动删除所有图片记录）
            cursor.execute("DELETE FROM albums WHERE id = ?", (album_id,))
            
            self.connection.commit()
            self.logger.info(f"相册删除成功: {album_name} (ID: {album_id}, 包含 {image_count} 张图片)")
            return True
            
        except sqlite3.Error as e:
            self.logger.error(f"相册删除失败: {e}")
            self.connection.rollback()
            return False
        finally:
            cursor.close()
    
    def clean_empty_albums(self) -> int:
        """
        清理空相册（没有图片的相册）
        
        返回：
            清理的相册数量
        
        异常：
            RuntimeError: 数据库连接未建立
        """
        if not self.connection:
            raise RuntimeError("数据库连接未建立，请使用上下文管理器")
        
        cursor = self.connection.cursor()
        
        try:
            # 查询所有空相册
            cursor.execute(
                """
                SELECT a.id, a.name
                FROM albums a
                LEFT JOIN images i ON a.id = i.album_id
                GROUP BY a.id
                HAVING COUNT(i.id) = 0
                """
            )
            empty_albums = cursor.fetchall()
            
            if not empty_albums:
                self.logger.info("没有找到空相册")
                return 0
            
            # 删除所有空相册
            empty_album_ids = [album['id'] for album in empty_albums]
            empty_album_names = [album['name'] for album in empty_albums]
            
            placeholders = ','.join('?' * len(empty_album_ids))
            cursor.execute(
                f"DELETE FROM albums WHERE id IN ({placeholders})",
                empty_album_ids
            )
            
            self.connection.commit()
            count = len(empty_albums)
            self.logger.info(f"清理了 {count} 个空相册: {', '.join(empty_album_names)}")
            return count
            
        except sqlite3.Error as e:
            self.logger.error(f"清理空相册失败: {e}")
            self.connection.rollback()
            return 0
        finally:
            cursor.close()
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        获取数据库统计信息
        
        返回：
            包含统计信息的字典，包括：
            - total_albums: 相册总数
            - total_images: 图片总数
            - empty_albums: 空相册数量
            - total_size: 所有图片的总大小（字节）
            - db_file_size: 数据库文件大小（字节）
            - largest_album: 图片数量最多的相册信息
            - latest_upload: 最近上传的图片信息
        
        异常：
            RuntimeError: 数据库连接未建立
        """
        if not self.connection:
            raise RuntimeError("数据库连接未建立，请使用上下文管理器")
        
        cursor = self.connection.cursor()
        
        try:
            # 获取相册总数
            cursor.execute("SELECT COUNT(*) as count FROM albums")
            total_albums = cursor.fetchone()['count']
            
            # 获取图片总数
            cursor.execute("SELECT COUNT(*) as count FROM images")
            total_images = cursor.fetchone()['count']
            
            # 获取空相册数量
            cursor.execute(
                """
                SELECT COUNT(*) as count
                FROM albums a
                LEFT JOIN images i ON a.id = i.album_id
                GROUP BY a.id
                HAVING COUNT(i.id) = 0
                """
            )
            empty_albums_result = cursor.fetchall()
            empty_albums = len(empty_albums_result)
            
            # 获取所有图片的总大小
            cursor.execute("SELECT COALESCE(SUM(size), 0) as total_size FROM images")
            total_size = cursor.fetchone()['total_size']
            
            # 获取数据库文件大小
            db_file_size = 0
            try:
                db_path = Path(self.db_path)
                if db_path.exists():
                    db_file_size = db_path.stat().st_size
            except Exception as e:
                self.logger.warning(f"无法获取数据库文件大小: {e}")
            
            # 获取图片数量最多的相册
            largest_album = None
            cursor.execute(
                """
                SELECT a.name, COUNT(i.id) as image_count
                FROM albums a
                LEFT JOIN images i ON a.id = i.album_id
                GROUP BY a.id
                ORDER BY image_count DESC
                LIMIT 1
                """
            )
            largest_result = cursor.fetchone()
            if largest_result and largest_result['image_count'] > 0:
                largest_album = {
                    'name': largest_result['name'],
                    'image_count': largest_result['image_count']
                }
            
            # 获取最近上传的图片
            latest_upload = None
            cursor.execute(
                """
                SELECT i.file_name, a.name as album_name, i.uploaded_at
                FROM images i
                JOIN albums a ON i.album_id = a.id
                ORDER BY i.uploaded_at DESC
                LIMIT 1
                """
            )
            latest_result = cursor.fetchone()
            if latest_result:
                latest_upload = {
                    'file_name': latest_result['file_name'],
                    'album_name': latest_result['album_name'],
                    'uploaded_at': latest_result['uploaded_at']
                }
            
            # 构建统计信息字典
            statistics = {
                'total_albums': total_albums,
                'total_images': total_images,
                'empty_albums': empty_albums,
                'total_size': total_size,
                'db_file_size': db_file_size,
                'largest_album': largest_album,
                'latest_upload': latest_upload
            }
            
            self.logger.info(f"统计信息获取成功: {total_albums} 个相册, {total_images} 张图片")
            return statistics
            
        except sqlite3.Error as e:
            self.logger.error(f"获取统计信息失败: {e}")
            raise
        finally:
            cursor.close()
