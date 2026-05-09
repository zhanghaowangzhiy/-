"""数据模型定义"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class BiographyRequest(BaseModel):
    """传记生成请求"""
    title: str = Field(..., description="历史人物名称")
    mihe_key: Optional[str] = Field(None, description="额外密钥")


class BiographyContent(BaseModel):
    """传记内容"""
    content: str = Field(..., description="传记正文")
    title: str = Field(..., description="标题")


class ImageInfo(BaseModel):
    """图片信息"""
    url: str
    description: str
    credit: Optional[str] = None


class VideoResult(BaseModel):
    """视频生成结果"""
    draft_id: str = Field(..., description="视频草稿ID")
    status: str = Field(..., description="生成状态")
    video_path: Optional[str] = Field(None, description="视频文件路径")
    video_url: Optional[str] = Field(None, description="视频访问URL")
    audio_url: Optional[str] = Field(None, description="音频URL")
    images: List[str] = Field(default_factory=list, description="使用的图片列表")


class WorkflowResult(BaseModel):
    """工作流执行结果"""
    success: bool
    biography: Optional[BiographyContent] = None
    images: List[ImageInfo] = Field(default_factory=list)
    audio_url: Optional[str] = None
    video: Optional[VideoResult] = None
    error: Optional[str] = None
    execution_time: Optional[float] = None


class HealthResponse(BaseModel):
    """健康检查响应"""
    status: str = "ok"
    timestamp: datetime
    version: str = "1.0.0"
