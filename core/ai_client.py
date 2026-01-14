"""AI API客户端模块"""
import os
from typing import List, Dict, Generator, Optional
from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential
import config


class AIClient:
    """AI服务统一客户端"""

    def __init__(self, model: str = config.Config.DEFAULT_MODEL):
        self.model = model
        self.config = config.Config.get_model_config(model)
        self.api_key = self.config.get("api_key")
        self.base_url = self.config.get("base_url")

        if not self.api_key:
            raise ValueError(f"未配置模型 {model} 的API密钥")

        self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        """调用聊天接口"""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature or config.Config.TEMPERATURE,
            max_tokens=max_tokens or self.config.get("max_tokens", config.Config.MAX_TOKENS),
            **kwargs
        )
        return response.choices[0].message.content

    def stream_chat(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> Generator[str, None, None]:
        """流式聊天接口"""
        stream = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature or config.Config.TEMPERATURE,
            max_tokens=max_tokens or self.config.get("max_tokens", config.Config.MAX_TOKENS),
            stream=True,
            **kwargs
        )
        for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

    def analyze_resume(self, resume_text: str) -> Dict:
        """分析简历"""
        prompt = f"""你是一位专业的简历分析专家。请分析以下简历内容，并输出分析结果。

## 简历内容
{resume_text}

## 请按照以下JSON格式输出：
{{
    "quality_score": 85,  // 简历质量评分 (0-100)
    "strengths": ["优点1", "优点2"],  // 简历优点
    "issues": ["问题1", "问题2"],  // 简历问题
    "suggestions": ["建议1", "建议2"]  // 改进建议
}}

请只输出JSON，不要包含其他内容。"""

        try:
            response = self.chat([{"role": "user", "content": prompt}])
            import json
            # 尝试提取JSON部分
            start_idx = response.find("{")
            end_idx = response.rfind("}") + 1
            if start_idx >= 0 and end_idx > start_idx:
                json_str = response[start_idx:end_idx]
                return json.loads(json_str)
            return {"error": "无法解析AI响应"}
        except Exception as e:
            return {"error": f"分析失败: {str(e)}"}

    def optimize_resume(
        self,
        resume_text: str,
        job_description: Optional[str] = None,
        custom_requirements: Optional[str] = None
    ) -> Dict:
        """优化简历"""
        job_section = ""
        if job_description:
            job_section = f"""
## 职位描述
{job_description}
"""

        custom_section = ""
        if custom_requirements:
            custom_section = f"""
## 自定义优化要求
{custom_requirements}
"""

        prompt = f"""你是一位专业的简历优化专家。请根据以下信息优化用户的简历。

## 当前简历内容
{resume_text}
{job_section}
{custom_section}

## 优化要求
1. 突出与职位相关的技能和经验（如果提供了职位描述）
2. 使用STAR原则重新组织经历描述
3. 量化成果和成就
4. 优化语言表达，使其更专业简洁
5. 保持原简历的基本格式结构
6. 确保所有信息真实可信，不要编造不存在的内容
7. 按照用户提供的自定义要求进行优化

## 请按照以下JSON格式输出：
{{
    "optimized_resume": "优化后的完整简历内容",
    "changes_summary": [
        {{"section": "章节名称", "change": "修改内容说明"}}
    ],
    "improvement_suggestions": ["改进建议1", "改进建议2"]
}}

请只输出JSON，不要包含其他内容。确保optimized_resume是完整的简历文本。"""

        try:
            response = self.chat([{"role": "user", "content": prompt}])
            import json
            # 尝试提取JSON部分
            start_idx = response.find("{")
            end_idx = response.rfind("}") + 1
            if start_idx >= 0 and end_idx > start_idx:
                json_str = response[start_idx:end_idx]
                return json.loads(json_str)
            return {"error": "无法解析AI响应"}
        except Exception as e:
            return {"error": f"优化失败: {str(e)}"}

    def get_model_info(self) -> Dict:
        """获取模型信息"""
        return {
            "model": self.model,
            "display_name": self.config.get("display_name", ""),
            "base_url": self.base_url,
            "max_tokens": self.config.get("max_tokens", 0),
        }
