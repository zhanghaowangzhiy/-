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
        # 优先使用 llm_model，如果没有则用 deepseek_model
        self.model = self.settings.llm_model or self.settings.deepseek_model

    async def generate_biography(self, title: str) -> Dict[str, Any]:
        """
        生成历史人物传记

        Args:
            title: 历史人物名称

        Returns:
            包含 content 和 title 的字典
        """
        # 模拟模式：当没有 API Key 时返回模拟数据
        if not self.api_key:
            return self._generate_mock_biography(title)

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
            return self._extract_json_from_response(content)

    def _generate_mock_biography(self, title: str) -> Dict[str, Any]:
        """生成模拟传记数据（当 API Key 未配置时）"""
        import random

        # 历史人物模拟数据
        mock_data = {
            "武则天": {
                "title": "武则天：中国历史上唯一的女皇帝",
                "content": """武则天（624年－705年）于公元624年诞生于并州文水（今山西文水）。

14岁，被唐太宗选入宫中，封为才人。
31岁，与唐高宗李治相识，后入宫为昭仪。
32岁，在感业寺出家为尼，后被高宗接入宫中。
36岁，被册封为皇后，开始参与朝政。
40岁，高宗患病，武则天开始临朝称制。
60岁，唐高宗驾崩，武则天先后废立中宗、睿宗。
67岁，武则天登基称帝，建立武周政权。
73岁，被迫退位，唐中宗复位。
81岁，武则天病逝于洛阳上阳宫。

武则天是中国历史上唯一的正统女皇帝，开创了殿试、武举等制度，对后世产生了深远影响。"""
            },
            "秦始皇": {
                "title": "秦始皇：千古一帝，统一六国",
                "content": """秦始皇嬴政（前259年－前210年）于公元前259年诞生于赵国邯郸。

13岁，继承秦王之位。
22岁，开始亲政，平定嫪毐叛乱。
39岁，统一六国，建立秦朝，自称"始皇帝"。
40岁，实行书同文、车同轨，统一度量衡。
42岁，修建万里长城以抵御匈奴。
50岁，在东巡途中病逝于沙丘。

秦始皇结束了春秋战国以来的诸侯割据局面，建立了中国历史上第一个大一统王朝。"""
            },
            "成吉思汗": {
                "title": "成吉思汗：一代天骄，横扫欧亚",
                "content": """成吉思汗铁木真（1162年－1227年）于1162年诞生于蒙古乞颜部。

9岁，父亲被毒杀，部族离散。
13岁，被仇敌追杀，艰难度日。
18岁，迎回妻子孛尔帖。
38岁，统一蒙古各部，建立大蒙古国。
44岁，制定《成吉思汗法典》。
52岁，发动西征，征服花刺子模。
60岁，灭西夏。
66岁，病逝于六盘山。

成吉思汗建立了人类历史上版图最大的蒙古帝国，其后代建立了元朝。"""
            }
        }

        # 检查是否有预设数据
        for key, data in mock_data.items():
            if key in title or title in key:
                return data

        # 通用模拟数据
        return {
            "title": f"{title}的传奇一生",
            "content": f"""{title}是中国历史上一位重要的人物。

早年，{title}展现出非凡的才能和智慧。
中年，{title}在历史舞台上发挥了重要作用。
晚年，{title}依然保持着卓越的领导力。
{title}的一生充满了传奇色彩，为后世留下了宝贵的精神财富。"""
        }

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
