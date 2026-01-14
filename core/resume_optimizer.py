"""简历优化模块"""
from typing import Optional, Dict
from models.resume import Resume
from models.job_description import JobDescription
from core.ai_client import AIClient


class ResumeOptimizer:
    """简历优化器"""

    def __init__(self, ai_client: AIClient):
        self.ai_client = ai_client

    def analyze(self, resume: Resume) -> Dict:
        """分析简历"""
        return self.ai_client.analyze_resume(resume.raw_text)

    def optimize(
        self,
        resume: Resume,
        job_description: Optional[JobDescription] = None,
        custom_requirements: Optional[str] = None
    ) -> Dict:
        """优化简历"""
        job_desc_text = job_description.raw_text if job_description else None

        result = self.ai_client.optimize_resume(
            resume.raw_text,
            job_desc_text,
            custom_requirements
        )

        # 更新简历对象
        if "optimized_resume" in result:
            resume.optimized_text = result["optimized_resume"]

        if "changes_summary" in result:
            resume.changes = result["changes_summary"]

        if "improvement_suggestions" in result:
            resume.optimization_suggestions = result["improvement_suggestions"]

        return result

    def match_job(
        self,
        resume: Resume,
        job_description: JobDescription
    ) -> Dict:
        """匹配职位"""
        prompt = f"""你是一位专业的职位匹配专家。请分析简历与职位的匹配度。

## 简历内容
{resume.raw_text}

## 职位描述
{job_description.raw_text}

## 请按照以下JSON格式输出：
{{
    "match_score": 75,  // 匹配度评分 (0-100)
    "matched_skills": ["技能1", "技能2"],  // 匹配的技能
    "missing_skills": ["技能1", "技能2"],  // 缺失的技能
    "matched_experience": "相关经历说明",
    "improvement_tips": ["建议1", "建议2"]
}}

请只输出JSON，不要包含其他内容。"""

        try:
            response = self.ai_client.chat([{"role": "user", "content": prompt}])
            import json
            # 尝试提取JSON部分
            start_idx = response.find("{")
            end_idx = response.rfind("}") + 1
            if start_idx >= 0 and end_idx > start_idx:
                json_str = response[start_idx:end_idx]
                return json.loads(json_str)
            return {"error": "无法解析AI响应"}
        except Exception as e:
            return {"error": f"匹配分析失败: {str(e)}"}
