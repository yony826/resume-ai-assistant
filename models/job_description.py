"""职位描述数据模型"""
from typing import List
from dataclasses import dataclass, field


@dataclass
class JobDescription:
    """职位描述数据模型"""
    # 原始内容
    raw_text: str = ""

    # 结构化信息
    title: str = ""
    company: str = ""
    location: str = ""
    requirements: List[str] = field(default_factory=list)
    responsibilities: List[str] = field(default_factory=list)
    skills: List[str] = field(default_factory=list)
    experience_level: str = ""
    salary: str = ""

    def is_empty(self) -> bool:
        """检查职位描述是否为空"""
        return not bool(self.raw_text.strip())

    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "title": self.title,
            "company": self.company,
            "location": self.location,
            "requirements": self.requirements,
            "responsibilities": self.responsibilities,
            "skills": self.skills,
            "experience_level": self.experience_level,
            "salary": self.salary,
        }
