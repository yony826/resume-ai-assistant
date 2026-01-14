"""文件工具模块"""
import os
from typing import Optional


def validate_file_size(file_size: int, max_size: int = 10 * 1024 * 1024) -> bool:
    """验证文件大小"""
    return file_size <= max_size


def validate_file_type(filename: str, allowed_types: list) -> bool:
    """验证文件类型"""
    file_ext = filename.lower().split(".")[-1]
    return file_ext in allowed_types


def get_file_extension(filename: str) -> Optional[str]:
    """获取文件扩展名"""
    if "." in filename:
        return filename.lower().split(".")[-1]
    return None


def ensure_directory(path: str) -> None:
    """确保目录存在"""
    if not os.path.exists(path):
        os.makedirs(path)


def clean_temp_files(directory: str, pattern: str = None) -> None:
    """清理临时文件"""
    if not os.path.exists(directory):
        return

    for filename in os.listdir(directory):
        if pattern and not filename.startswith(pattern):
            continue
        filepath = os.path.join(directory, filename)
        if os.path.isfile(filepath):
            os.remove(filepath)
