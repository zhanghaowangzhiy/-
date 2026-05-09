"""搜索服务模块 - 查找历史人物相关图片"""
import httpx
from typing import List, Dict, Any
from app.config import get_settings


class SearchService:
    """图片搜索服务"""

    def __init__(self):
        self.settings = get_settings()
        self.api_key = self.settings.search_api_key

    async def search_images(self, query: str, count: int = 4) -> List[Dict[str, Any]]:
        """
        搜索历史人物相关图片

        Args:
            query: 搜索关键词（历史人物名称）
            count: 返回图片数量

        Returns:
            图片信息列表
        """
        # 使用 DuckDuckGo 图片搜索（免费，无需 API Key）
        try:
            return await self._search_duckduckgo(query, count)
        except Exception as e:
            # 降级方案：返回占位图
            return self._get_placeholder_images(query, count)

    async def _search_duckduckgo(self, query: str, count: int) -> List[Dict[str, Any]]:
        """使用 DuckDuckGo 搜索图片"""
        async with httpx.AsyncClient(timeout=30.0) as client:
            # DuckDuckGo 图片搜索 API
            url = "https://api.duckduckgo.com/"
            params = {
                "q": query,
                "format": "json",
                "no_html": "1",
                "skip_disambig": "1"
            }

            response = await client.get(url, params=params)
            response.raise_for_status()
            result = response.json()

            images = []
            # 从 RelatedTopics 中提取图片
            for topic in result.get("RelatedTopics", []):
                if "Image" in topic and len(images) < count:
                    images.append({
                        "url": topic["Image"],
                        "description": topic.get("Text", query),
                        "credit": "DuckDuckGo"
                    })

            if not images:
                return self._get_placeholder_images(query, count)

            return images[:count]

    def _get_placeholder_images(self, query: str, count: int) -> List[Dict[str, Any]]:
        """返回占位图（当搜索失败时）"""
        # 使用 Wikipedia 公共领域图片作为备选
        base_url = "https://upload.wikimedia.org/wikipedia/commons/thumb"
        return [
            {
                "url": f"https://via.placeholder.com/800x600.png?text={query}",
                "description": f"{query}示意图",
                "credit": "Placeholder"
            }
            for _ in range(min(count, 1))
        ]


search_service = SearchService()
