"""语音合成服务（TTS）"""
import base64
import hashlib
import hmac
import time
from typing import Optional
import httpx
from app.config import get_settings


class TTSService:
    """文字转语音服务"""

    def __init__(self):
        self.settings = get_settings()
        self.api_key = self.settings.tts_api_key
        self.region = self.settings.tts_region
        self.audio_url = self.settings.tts_audio_url

    async def text_to_speech(
        self,
        text: str,
        voice: str = "xiaomei",
        format: str = "mp3",
        sample_rate: int = 16000
    ) -> str:
        """
        将文字转换为语音

        Args:
            text: 要转换的文字
            voice: 语音名称
            format: 音频格式
            sample_rate: 采样率

        Returns:
            音频文件的 Base64 编码字符串
        """
        # 如果没有配置 TTS API，返回模拟数据
        if not self.api_key:
            return self._generate_mock_audio(text)

        # 使用阿里云 TTS API
        try:
            return await self._aliyun_tts(text, voice, format, sample_rate)
        except Exception as e:
            # 降级：返回模拟音频
            return self._generate_mock_audio(text)

    async def _aliyun_tts(
        self,
        text: str,
        voice: str,
        format: str,
        sample_rate: int
    ) -> str:
        """阿里云 TTS API 调用"""
        app_key = self.api_key

        # 构建请求
        payload = {
            "appkey": app_key,
            "text": text,
            "format": format,
            "sample_rate": sample_rate,
            "voice": voice
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(self.audio_url, json=payload)
            response.raise_for_status()

            # 返回 Base64 编码的音频
            audio_data = response.content
            return base64.b64encode(audio_data).decode("utf-8")

    def _generate_mock_audio(self, text: str) -> str:
        """
        生成模拟音频数据（当 TTS 服务不可用时）

        实际项目中，这里应该返回真实的音频文件 URL 或 Base64 数据
        """
        # 返回一个占位符，表示音频生成成功
        # 实际项目中，这里可以是存储到 OSS 的音频 URL
        mock_audio_info = {
            "type": "mock",
            "text_length": len(text),
            "timestamp": int(time.time())
        }
        import json
        return base64.b64encode(
            json.dumps(mock_audio_info).encode()
        ).decode("utf-8")

    def _generate_signature(self, access_key_secret: str, params: dict) -> str:
        """生成阿里云 API 签名"""
        sorted_params = sorted(params.items())
        canonicalized_query_string = "&".join([
            f"{k}={v}" for k, v in sorted_params
        ])
        string_to_sign = f"GET&%2F&{canonicalized_query_string}"
        return base64.b64encode(
            hmac.new(
                f"{access_key_secret}&".encode(),
                string_to_sign.encode(),
                hashlib.sha1
            ).digest()
        ).decode()


tts_service = TTSService()
