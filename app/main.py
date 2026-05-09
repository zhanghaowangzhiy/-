"""FastAPI 主入口 - 历史人物传记视频生成服务"""
import logging
from datetime import datetime
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.models import (
    BiographyRequest,
    WorkflowResult,
    HealthResponse
)
from app.workflow.generator import biography_workflow

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    settings = get_settings()
    logger.info(f"服务启动，监听 {settings.host}:{settings.port}")
    logger.info(f"DeepSeek API: {'已配置' if settings.deepseek_api_key else '未配置'}")
    logger.info(f"剪映 API: {'已配置' if settings.jianying_api_key else '未配置'}")
    logger.info(f"TTS API: {'已配置' if settings.tts_api_key else '未配置'}")
    yield
    logger.info("服务关闭")


# 创建 FastAPI 应用
app = FastAPI(
    title="历史人物传记视频生成服务",
    description="""
基于 Coze 工作流实现的 AI 历史人物传记视频生成服务。

## 功能

- **生成传记**: 使用 DeepSeek AI 生成历史人物传记
- **搜索配图**: 自动搜索相关历史人物图片
- **语音合成**: 将文字内容转换为语音
- **视频生成**: 调用剪映 API 生成视频

## 工作流

```
输入人物名称 → AI生成传记 → 搜索配图 → 文字转语音 → 视频合成 → 输出视频
```
    """,
    version="1.0.0",
    lifespan=lifespan
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["首页"])
async def root():
    """服务首页"""
    return {
        "service": "历史人物传记视频生成服务",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse, tags=["健康检查"])
async def health_check():
    """健康检查接口"""
    return HealthResponse(
        status="ok",
        timestamp=datetime.now(),
        version="1.0.0"
    )


@app.post("/api/biography/generate", response_model=WorkflowResult, tags=["传记生成"])
async def generate_biography(request: BiographyRequest):
    """
    生成历史人物传记视频

    输入一个人物名称，自动完成：
    1. AI 生成传记内容
    2. 搜索相关图片
    3. 文字转语音
    4. 创建视频草稿
    5. 添加字幕和素材
    6. 输出视频

    **注意**: 当前为模拟模式，需要配置真实的 API Key 才能生成完整视频
    """
    try:
        result = await biography_workflow.execute(request)
        return result
    except Exception as e:
        logger.error(f"生成失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/biography/generate-stream", tags=["传记生成"])
async def generate_biography_stream(
    request: BiographyRequest,
    background_tasks: BackgroundTasks
):
    """
    异步生成传记（流式进度）

    返回一个任务 ID，可通过 /api/biography/status/{task_id} 查询进度
    """
    import uuid
    task_id = str(uuid.uuid4())

    # TODO: 实现任务队列和状态存储
    # background_tasks.add_task(process_biography_task, task_id, request)

    return {
        "task_id": task_id,
        "status": "pending",
        "message": "任务已提交，请稍后查询状态",
        "status_url": f"/api/biography/status/{task_id}"
    }


@app.get("/api/biography/status/{task_id}", tags=["传记生成"])
async def get_biography_status(task_id: str):
    """
    查询传记生成任务状态

    **注意**: 需要先实现任务队列和状态存储
    """
    # TODO: 实现任务状态查询
    return {
        "task_id": task_id,
        "status": "not_implemented",
        "message": "请使用同步接口 /api/biography/generate"
    }


@app.get("/api/biography/steps", tags=["传记生成"])
async def get_workflow_steps():
    """
    获取工作流步骤说明

    返回完整工作流的各个步骤及其功能
    """
    return {
        "workflow": {
            "name": "历史人物传记视频生成",
            "steps": [
                {
                    "id": 1,
                    "name": "generate_biography",
                    "description": "使用 DeepSeek AI 生成历史人物传记内容",
                    "model": "deepseek-chat"
                },
                {
                    "id": 2,
                    "name": "search_images",
                    "description": "搜索历史人物相关的图片素材",
                    "source": "DuckDuckGo / Wikipedia"
                },
                {
                    "id": 3,
                    "name": "text_to_speech",
                    "description": "将传记文字内容转换为语音",
                    "voice": "xiaomei"
                },
                {
                    "id": 4,
                    "name": "create_video_draft",
                    "description": "调用剪映 API 创建视频草稿",
                    "platform": "jianying"
                },
                {
                    "id": 5,
                    "name": "add_captions",
                    "description": "为视频添加字幕",
                    "font": "江湖体"
                },
                {
                    "id": 6,
                    "name": "add_materials",
                    "description": "添加图片素材到视频",
                    "count": 4
                }
            ]
        }
    }


# 直接运行入口
if __name__ == "__main__":
    import uvicorn
    settings = get_settings()
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=True
    )
