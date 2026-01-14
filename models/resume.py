"""简历数据模型"""
from typing import Dict, List, Optional
from dataclasses import dataclass, field


@dataclass
class PersonalInfo:
    """个人信息"""
    name: str = ""
    email: str = ""
    phone: str = ""
    location: str = ""
    linkedin: str = ""
    github: str = ""


@dataclass
class Experience:
    """工作经历"""
    company: str = ""
    position: str = ""
    start_date: str = ""
    end_date: str = ""
    description: str = ""


@dataclass
class Education:
    """教育背景"""
    school: str = ""
    degree: str = ""
    degree_type: str = ""
    major: str = ""
    start_date: str = ""
    end_date: str = ""
    gpa: str = ""


@dataclass
class Project:
    """项目经历"""
    name: str = ""
    role: str = ""
    description: str = ""
    technologies: List[str] = field(default_factory=list)


@dataclass
class Resume:
    """简历数据模型"""
    # 原始内容
    raw_text: str = ""
    file_path: str = ""
    file_type: str = ""

    # 结构化信息
    personal_info: PersonalInfo = field(default_factory=PersonalInfo)
    summary: str = ""
    experience: List[Experience] = field(default_factory=list)
    education: List[Education] = field(default_factory=list)
    skills: List[str] = field(default_factory=list)
    projects: List[Project] = field(default_factory=list)
    certifications: List[str] = field(default_factory=list)

    # 优化结果
    optimized_text: str = ""
    optimization_suggestions: List[str] = field(default_factory=list)
    changes: List[Dict] = field(default_factory=list)

    # 元数据
    metadata: Dict = field(default_factory=dict)

    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "personal_info": {
                "name": self.personal_info.name,
                "email": self.personal_info.email,
                "phone": self.personal_info.phone,
                "location": self.personal_info.location,
            },
            "summary": self.summary,
            "experience": [
                {
                    "company": exp.company,
                    "position": exp.position,
                    "start_date": exp.start_date,
                    "end_date": exp.end_date,
                }
                for exp in self.experience
            ],
            "education": [
                {
                    "school": edu.school,
                    "degree": edu.degree,
                    "major": edu.major,
                }
                for edu in self.education
            ],
            "skills": self.skills,
            "projects": [
                {
                    "name": proj.name,
                    "role": proj.role,
                    "technologies": proj.technologies,
                }
                for proj in self.projects
            ],
        }
