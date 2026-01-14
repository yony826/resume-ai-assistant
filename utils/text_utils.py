"""文本工具模块"""
from typing import List
import re


def clean_text(text: str) -> str:
    """清理文本，去除多余空格和换行"""
    # 去除首尾空白
    text = text.strip()

    # 替换多个连续空格为单个空格
    text = re.sub(r"\s+", " ", text)

    return text


def truncate_text(text: str, max_length: int = 1000, suffix: str = "...") -> str:
    """截断文本"""
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def extract_keywords(text: str, keywords: List[str]) -> List[str]:
    """从文本中提取关键词"""
    found = []
    text_lower = text.lower()

    for keyword in keywords:
        if keyword.lower() in text_lower:
            found.append(keyword)

    return found


def highlight_changes(original: str, modified: str) -> str:
    """高亮显示变更（简单版）"""
    # 这里可以添加更复杂的差异对比逻辑
    # 简单版：返回修改后的文本
    return modified


def count_words(text: str) -> int:
    """统计字数"""
    # 中文+英文单词计数
    chinese_chars = len(re.findall(r"[\u4e00-\u9fff]", text))
    english_words = len(re.findall(r"\b[a-zA-Z]+\b", text))

    return chinese_chars + english_words


def count_tokens(text: str) -> int:
    """估算token数量（粗略估计）"""
    # 简单估算：中文字符按1 token，英文单词按1 token
    return count_words(text)


def format_date_range(start_date: str, end_date: str) -> str:
    """格式化日期范围"""
    if not start_date:
        return ""

    if not end_date or end_date.lower() == "至今":
        return f"{start_date} - 至今"

    return f"{start_date} - {end_date}"
