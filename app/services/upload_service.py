"""
上传服务

提供图片上传的业务逻辑处理
"""

import asyncio
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path
from sqlalchemy.orm import Session

import sys
sys.path.append('..')
from app.utils.imgbb_client import ImgBBClient
from app.services.album_service import AlbumService
from app.services.image_service import ImageService


logger = logging.getLogger(__name__)


class UploadService:
    """上传服务类"""

    # 支持的图片格式
    ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp'}

    # 最大文件大小（32MB）
    MAX_FILE_SIZE = 32 * 1024 * 1024

    @staticmethod
    def validate_file(file_path: str) -> tuple[bool, Optional[str]]:
        """
        验证文件类型和大小

        参数：
            file_path: 文件路径

        返回：
            (是否有效, 错误信息)
        """
        path = Path(file_path)

        # 检查文件是否存在
        if not path.exists():
            return False, "文件不存在"

        # 检查文件扩展名
        if path.suffix.lower() not in UploadService.ALLOWED_EXTENSIONS:
            return False, f"不支持的文件格式，仅支持: {', '.join(UploadService.ALLOWED_EXTENSIONS)}"

        # 检查文件大小
        file_size = path.stat().st_size
        if file_size > UploadService.MAX_FILE_SIZE:
            return False, f"文件大小超过限制（最大 32MB）"

        return True, None

    @staticmethod
    async def upload_single_image(
        db: Session,
        client: ImgBBClient,
        file_path: str,
        album_name: str,
        expiration: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        上传单张图片

        参数：
            db: 数据库会话
            client: ImgBB 客户端
            file_path: 文件路径
            album_name: 目标相册名称
            expiration: 过期时间（秒，可选）

        返回：
            上传结果字典
        """
        # 验证文件
        is_valid, error = UploadService.validate_file(file_path)
        if not is_valid:
            return {
                'success': False,
                'error': {'type': 'validation', 'message': error}
            }

        try:
            # 上传到 ImgBB
            result = await client.upload_file(file_path, expiration=expiration)

            if not result.get('success'):
                return result

            # 获取上传结果
            data = result['data']

            # 获取或创建相册
            album = AlbumService.get_or_create_album(db, album_name)

            # 保存图片记录到数据库
            image = ImageService.add_image(
                db=db,
                album_id=album.id,
                file_name=Path(file_path).name,
                file_path=file_path,
                url=data['url'],
                display_url=data['url_viewer'],
                delete_url=data['delete_url'],
                size=data['size']
            )

            db.commit()

            logger.info(f"图片上传成功: {file_path} -> {album_name}")

            return {
                'success': True,
                'data': {
                    'id': image.id,
                    'album_id': image.album_id,
                    'file_name': image.file_name,
                    'url': image.url,
                    'display_url': image.display_url,
                    'delete_url': image.delete_url,
                    'size': image.size,
                    'uploaded_at': image.uploaded_at.isoformat()
                }
            }

        except Exception as e:
            db.rollback()
            logger.error(f"图片上传失败: {e}")
            return {
                'success': False,
                'error': {'type': 'internal', 'message': f"上传失败: {str(e)}"}
            }

    @staticmethod
    async def upload_batch_images(
        db: Session,
        client: ImgBBClient,
        file_paths: List[str],
        album_name: str,
        max_concurrent: int = 5
    ) -> Dict[str, Any]:
        """
        批量上传图片（并发上传）

        参数：
            db: 数据库会话
            client: ImgBB 客户端
            file_paths: 文件路径列表
            album_name: 目标相册名称
            max_concurrent: 最大并发数

        返回：
            批量上传结果字典
        """
        if len(file_paths) > 10:
            return {
                'success': False,
                'error': {'type': 'validation', 'message': '最多同时上传 10 个文件'}
            }

        results = []
        succeeded = 0
        failed = 0

        # 使用信号量限制并发数
        semaphore = asyncio.Semaphore(max_concurrent)

        async def upload_with_semaphore(file_path: str):
            async with semaphore:
                return await UploadService.upload_single_image(
                    db, client, file_path, album_name
                )

        # 并发上传所有文件
        tasks = [upload_with_semaphore(fp) for fp in file_paths]
        upload_results = await asyncio.gather(*tasks, return_exceptions=True)

        # 统计结果
        for file_path, result in zip(file_paths, upload_results):
            if isinstance(result, Exception):
                results.append({
                    'file_name': Path(file_path).name,
                    'success': False,
                    'error': str(result)
                })
                failed += 1
            elif result.get('success'):
                results.append({
                    'file_name': Path(file_path).name,
                    'success': True,
                    'data': result['data']
                })
                succeeded += 1
            else:
                results.append({
                    'file_name': Path(file_path).name,
                    'success': False,
                    'error': result.get('error', {}).get('message', '未知错误')
                })
                failed += 1

        logger.info(f"批量上传完成: 成功 {succeeded}, 失败 {failed}")

        return {
            'success': True,
            'data': {
                'total': len(file_paths),
                'succeeded': succeeded,
                'failed': failed,
                'results': results
            }
        }
