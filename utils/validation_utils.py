"""验证工具模块"""
from typing import Optional
import re


def validate_email(email: str) -> bool:
    """验证邮箱格式"""
    if not email:
        return False

    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email))


def validate_phone(phone: str) -> bool:
    """验证电话号码格式"""
    if not phone:
        return False

    # 移除所有非数字字符
    digits = re.sub(r"\D", "", phone)

    # 中国手机号：11位数字，1开头
    if len(digits) == 11 and digits.startswith("1"):
        return True

    # 国际号码格式：+国家代码 + 数字
    if "+" in phone:
        return len(digits) >= 10

    # 其他格式
    return len(digits) >= 7


def validate_url(url: str) -> bool:
    """验证URL格式"""
    if not url:
        return False

    pattern = r"^(https?://|www\.)[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
    return bool(re.match(pattern, url))


def validate_resume_text(text: str, min_length: int = 100) -> bool:
    """验证简历文本"""
    if not text or len(text.strip()) < min_length:
        return False

    # 检查是否包含基本信息
    has_email = bool(re.search(r"[\w.-]+@[\w.-]+\.\w+", text))
    has_phone = bool(re.search(r"1\d{10}|\d{3,4}-\d{7,8}", text))

    return has_email or has_phone


def sanitize_filename(filename: str) -> str:
    """清理文件名"""
    # 移除或替换不安全的字符
    unsafe_chars = ['<', '>', ':', '"', '/', '\\', '|', '?', '*']
    for char in unsafe_chars:
        filename = filename.replace(char, ' ')

    # 去除首尾空格
    filename = filename.strip()

    # 限制长度
    if len(filename) > 200:
        filename = filename[:200]

    return filename


def validate_job_description(text: str, min_length: int = 50) -> bool:
    """验证职位描述"""
    if not text or len(text.strip()) < min_length:
        return False

    # 检查是否包含职位相关信息
    job_keywords = ["要求", "职责", "职位", "岗位", "经验", "技能"]
    text_lower = text.lower()

    for keyword in job_keywords:
        if keyword in text_lower:
            return True

    return False
