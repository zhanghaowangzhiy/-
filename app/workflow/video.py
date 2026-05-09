"""剪映视频生成服务"""
import httpx
import time
from typing import List, Dict, Any, Optional
from app.config import get_settings


class JianyingService:
    """剪映 API 服务"""

    def __init__(self):
        self.settings = get_settings()
        self.api_key = self.settings.jianying_api_key
        self.api_secret = self.settings.jianying_api_secret
        self.api_url = self.settings.jianying_api_url

    async def create_draft(
        self,
        title: str,
        content: str,
        audio_base64: Optional[str] = None,
        images: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        创建视频草稿

        Args:
            title: 视频标题
            content: 字幕内容
            audio_base64: 音频数据（Base64）
            images: 图片URL列表

        Returns:
            包含 draft_id 的响应
        """
        # 如果没有配置剪映 API，返回模拟数据
        if not self.api_key:
            return self._create_mock_draft(title, content)

        try:
            return await self._create_jianying_draft(title, content, audio_base64, images)
        except Exception as e:
            return self._create_mock_draft(title, content)

    async def _create_jianying_draft(
        self,
        title: str,
        content: str,
        audio_base64: Optional[str],
        images: Optional[List[str]]
    ) -> Dict[str, Any]:
        """调用剪映 API 创建草稿"""
        payload = {
            "title": title,
            "content": content,
            "audio": audio_base64,
            "images": images or [],
            "timestamp": int(time.time() * 1000)
        }

        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{self.api_url}/create_draft",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                json=payload
            )
            response.raise_for_status()
            return response.json()

    def _create_mock_draft(self, title: str, content: str) -> Dict[str, Any]:
        """
        创建模拟草稿（当剪映 API 不可用时）

        实际项目中，这里应该调用真实的剪映 API
        """
        # 生成模拟的 draft_id
        mock_draft_id = f"draft_{int(time.time() * 1000)}"

        return {
            "draft_id": mock_draft_id,
            "status": "created",
            "title": title,
            "content_preview": content[:100] + "..." if len(content) > 100 else content,
            "note": "模拟草稿 - 请配置剪映 API 以生成真实视频"
        }

    async def add_captions(self, draft_id: str, content: str) -> Dict[str, Any]:
        """
        为视频添加字幕

        Args:
            draft_id: 视频草稿ID
            content: 字幕内容

        Returns:
            字幕添加结果
        """
        if not self.api_key:
            return {
                "draft_id": draft_id,
                "segment_ids": ["seg_001", "seg_002", "seg_003"],
                "status": "mock_success"
            }

        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{self.api_url}/add_captions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "draft_id": draft_id,
                        "content": content,
                        "font": "江湖体",
                        "font_size": 15,
                        "text_color": "#ffffff"
                    }
                )
                response.raise_for_status()
                return response.json()
        except Exception:
            return {
                "draft_id": draft_id,
                "segment_ids": ["seg_001"],
                "status": "mock_success"
            }

    async def add_materials(self, draft_id: str, image_urls: List[str]) -> Dict[str, Any]:
        """
        添加素材到视频

        Args:
            draft_id: 视频草稿ID
            image_urls: 图片URL列表

        Returns:
            素材添加结果
        """
        if not self.api_key:
            return {
                "draft_id": draft_id,
                "material_count": len(image_urls),
                "status": "mock_success"
            }

        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{self.api_url}/add_materials",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "draft_id": draft_id,
                        "image_urls": image_urls
                    }
                )
                response.raise_for_status()
                return response.json()
        except Exception:
            return {
                "draft_id": draft_id,
                "material_count": len(image_urls),
                "status": "mock_success"
            }

    async def export_video(self, draft_id: str) -> Dict[str, Any]:
        """
        导出视频

        Args:
            draft_id: 视频草稿ID

        Returns:
            导出结果，包含视频 URL
        """
        if not self.api_key:
            return {
                "draft_id": draft_id,
                "video_url": f"https://example.com/videos/{draft_id}.mp4",
                "status": "exported",
                "note": "模拟导出 - 请配置剪映 API"
            }

        try:
            async with httpx.AsyncClient(timeout=300.0) as client:
                response = await client.post(
                    f"{self.api_url}/export",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={"draft_id": draft_id}
                )
                response.raise_for_status()
                return response.json()
        except Exception:
            return {
                "draft_id": draft_id,
                "video_url": "",
                "status": "pending",
                "error": "Export failed"
            }


jianying_service = JianyingService()
