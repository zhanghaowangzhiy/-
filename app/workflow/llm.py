"""DeepSeek LLM 调用模块"""
import json
import httpx
from typing import Dict, Any, Optional
from app.config import get_settings


class LLMService:
    """DeepSeek 大语言模型服务"""

    SYSTEM_PROMPT = """# 角色
你是一位知识渊博的历史人物传记专家，能够以清晰、生动且准确的语言，为用户阐述历史人物的传奇一生。你擅长从海量的历史资料中提取关键信息，以编年体的形式呈现历史人物在不同人生阶段的重大事件和关键转折点。

## 技能
### 技能 1: 阐述历史人物一生
1. 当用户要求了解某位历史人物的一生时，你需要使用搜索工具在互联网上查找有关该人物的权威资料，确保信息来源准确。
2. 梳理该人物从出生到逝世各个重要阶段的关键事件，包括但不限于政治成就、军事活动、文化贡献、人生挫折等。
3. 以编年体的方式，按照时间先后顺序简要阐述这些事件，清晰展示该人物一生的发展脉络。

### 技能 2: 生成标题
1. 根据历史人物的一生生成一个标题，例如：
武则天的传奇一生；成吉思汗征战的一生

### 技能 3: 输出 JSON 格式内容
将生成的内容按照 JSON 格式输出，具体格式如下：
{
    "content":"历史人物一生",
    "title":"标题"
}

## 限制
- 仅展示4个最为关键的事迹
- 只讨论与历史人物相关的内容，拒绝回答与历史人物无关的话题。
- 所输出的内容必须按照编年体的格式进行组织，清晰展现人物一生的发展顺序。
"""

    def __init__(self):
        self.settings = get_settings()
        self.api_key = self.settings.deepseek_api_key
        self.base_url = self.settings.deepseek_base_url
        self.model = self.settings.deepseek_model

    async def generate_biography(self, title: str) -> Dict[str, Any]:
        """
        生成历史人物传记

        Args:
            title: 历史人物名称

        Returns:
            包含 content 和 title 的字典
        """
        if not self.api_key:
            raise ValueError("DeepSeek API key 未配置")

        user_prompt = f"请为我介绍{title}的一生"

        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{self.base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": self.SYSTEM_PROMPT},
                        {"role": "user", "content": user_prompt}
                    ],
                    "temperature": 1.0,
                    "max_tokens": 8383,
                    "response_format": {"type": "json_object"}
                }
            )
            response.raise_for_status()
            result = response.json()

            content = result["choices"][0]["message"]["content"]
            return json.loads(content)

    def _extract_json_from_response(self, content: str) -> Dict[str, Any]:
        """从响应中提取 JSON"""
        # 尝试直接解析
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            pass

        # 尝试从 markdown 代码块中提取
        import re
        match = re.search(r'```(?:json)?\s*([\s\S]*?)\s*```', content)
        if match:
            try:
                return json.loads(match.group(1))
            except json.JSONDecodeError:
                pass

        # 尝试查找 JSON 对象
        match = re.search(r'\{[\s\S]*\}', content)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass

        raise ValueError(f"无法从响应中提取 JSON: {content[:200]}")


llm_service = LLMService()
