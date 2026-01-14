"""简历解析模块"""
import os
import io
from typing import Optional, Dict
from PyPDF2 import PdfReader
from docx import Document
from models.resume import Resume, PersonalInfo


class ResumeParser:
    """简历解析器"""

    def __init__(self):
        self.supported_formats = ["pdf", "docx"]

    def parse(self, file_path: str = None, file_content: bytes = None,
              file_type: str = None) -> Resume:
        """解析简历文件"""
        if file_content and file_type:
            return self._parse_from_bytes(file_content, file_type)
        elif file_path:
            return self._parse_from_file(file_path)
        else:
            raise ValueError("必须提供文件内容或文件路径")

    def _parse_from_file(self, file_path: str) -> Resume:
        """从文件路径解析"""
        file_type = file_path.lower().split(".")[-1]

        if file_type not in self.supported_formats:
            raise ValueError(f"不支持的文件格式: {file_type}")

        with open(file_path, "rb") as f:
            content = f.read()
            return self._parse_from_bytes(content, file_type)

    def _parse_from_bytes(self, file_content: bytes, file_type: str) -> Resume:
        """从字节数据解析"""
        resume = Resume()

        if file_type == "pdf":
            resume.raw_text = self._parse_pdf(file_content)
            resume.file_type = "pdf"
        elif file_type == "docx":
            resume.raw_text = self._parse_docx(file_content)
            resume.file_type = "docx"
        else:
            raise ValueError(f"不支持的文件格式: {file_type}")

        # 尝试结构化解析
        self._extract_structured_info(resume)

        return resume

    def _parse_pdf(self, file_content: bytes) -> str:
        """解析PDF文件"""
        try:
            pdf_file = io.BytesIO(file_content)
            reader = PdfReader(pdf_file)

            text_parts = []
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    text_parts.append(text)

            return "\n".join(text_parts)
        except Exception as e:
            raise ValueError(f"PDF解析失败: {str(e)}")

    def _parse_docx(self, file_content: bytes) -> str:
        """解析Word文档"""
        try:
            doc_file = io.BytesIO(file_content)
            doc = Document(doc_file)

            text_parts = []
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_parts.append(paragraph.text)

            return "\n".join(text_parts)
        except Exception as e:
            raise ValueError(f"Word文档解析失败: {str(e)}")

    def _extract_structured_info(self, resume: Resume) -> None:
        """尝试从文本中提取结构化信息"""
        text = resume.raw_text

        # 提取个人信息
        resume.personal_info = self._extract_personal_info(text)

        # 提取个人简介
        resume.summary = self._extract_summary(text)

        # 提取技能
        resume.skills = self._extract_skills(text)

        # 提取工作经历（简化版）
        resume.experience = self._extract_experience(text)

        # 提取教育背景（简化版）
        resume.education = self._extract_education(text)

    def _extract_personal_info(self, text: str) -> PersonalInfo:
        """提取个人信息"""
        import re

        info = PersonalInfo()

        # 提取邮箱
        email_pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
        email_match = re.search(email_pattern, text)
        if email_match:
            info.email = email_match.group()

        # 提取电话（简化版）
        phone_pattern = r"(?:\+?86)?\s*[1-9]\d{1,2}[-.\s]?\d{4}[-.\s]?\d{4}"
        phone_match = re.search(phone_pattern, text)
        if phone_match:
            info.phone = phone_match.group()

        # 提取姓名（简化版，假设姓名在开头）
        lines = text.split("\n")
        if lines:
            first_line = lines[0].strip()
            # 过滤掉邮箱和电话
            if "@" not in first_line and not re.search(r"\d{4}", first_line):
                info.name = first_line

        return info

    def _extract_summary(self, text: str) -> str:
        """提取个人简介"""
        # 简化版：寻找可能的简介部分
        keywords = ["个人简介", "简介", "自我介绍", "个人总结", "Profile", "Summary"]
        for keyword in keywords:
            idx = text.lower().find(keyword.lower())
            if idx >= 0:
                # 获取该部分的内容
                section = text[idx + len(keyword):].strip()
                # 截取前500个字符
                lines = section.split("\n")[:5]
                return "\n".join(lines)
        return ""

    def _extract_skills(self, text: str) -> list:
        """提取技能"""
        keywords = ["技能", "Skills", "技术栈", "专业技能", "技术能力"]
        skills = []

        for keyword in keywords:
            idx = text.lower().find(keyword.lower())
            if idx >= 0:
                section = text[idx + len(keyword):].strip()
                # 获取该部分的文本
                lines = section.split("\n")
                # 简单分割技能
                for line in lines[:10]:
                    if line.strip():
                        # 用分隔符分割
                        parts = re.split(r"[,，、|]", line)
                        for part in parts:
                            part = part.strip()
                            if part and len(part) < 50:
                                skills.append(part)
                break

        # 去重
        skills = list(dict.fromkeys(skills))
        return skills[:20]  # 限制数量

    def _extract_experience(self, text: str) -> list:
        """提取工作经历（简化版）"""
        # 这是一个简化版本，实际应用中需要更复杂的解析逻辑
        return []

    def _extract_education(self, text: str) -> list:
        """提取教育背景（简化版）"""
        # 这是一个简化版本，实际应用中需要更复杂的解析逻辑
        return []

    def validate_file(self, file_path: str) -> bool:
        """验证文件是否有效"""
        if not os.path.exists(file_path):
            return False

        file_type = file_path.lower().split(".")[-1]
        if file_type not in self.supported_formats:
            return False

        # 检查文件大小
        file_size = os.path.getsize(file_path)
        if file_size > 10 * 1024 * 1024:  # 10MB
            return False

        return True

    def detect_format(self, file_name: str) -> Optional[str]:
        """检测文件格式"""
        file_type = file_name.lower().split(".")[-1]
        if file_type in self.supported_formats:
            return file_type
        return None


import re  # 导入re模块
