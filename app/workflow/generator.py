"""工作流编排器 - 整合所有服务实现完整流程"""
import time
import logging
from typing import Dict, Any
from app.workflow.llm import llm_service
from app.workflow.search import search_service
from app.workflow.tts import tts_service
from app.workflow.video import jianying_service
from app.models import BiographyRequest, WorkflowResult, BiographyContent, ImageInfo, VideoResult

logger = logging.getLogger(__name__)


class BiographyWorkflow:
    """历史人物传记视频生成工作流"""

    async def execute(self, request: BiographyRequest) -> WorkflowResult:
        """
        执行完整的工作流

        流程:
        1. LLM 生成传记内容
        2. 搜索相关图片
        3. 文字转语音
        4. 创建视频草稿
        5. 添加字幕
        6. 添加素材
        7. 导出视频

        Args:
            request: 传记请求

        Returns:
            工作流执行结果
        """
        start_time = time.time()
        result = WorkflowResult(success=False)

        try:
            logger.info(f"开始执行工作流: {request.title}")

            # ========== 步骤 1: 生成传记内容 ==========
            logger.info("步骤 1/6: 生成传记内容...")
            biography_data = await llm_service.generate_biography(request.title)
            biography = BiographyContent(
                content=biography_data.get("content", ""),
                title=biography_data.get("title", request.title)
            )
            result.biography = biography
            logger.info(f"传记生成完成: {biography.title}")

            # ========== 步骤 2: 搜索配图 ==========
            logger.info("步骤 2/6: 搜索相关图片...")
            image_results = await search_service.search_images(request.title, count=4)
            result.images = [
                ImageInfo(
                    url=img.get("url", ""),
                    description=img.get("description", ""),
                    credit=img.get("credit")
                )
                for img in image_results
            ]
            logger.info(f"找到 {len(result.images)} 张图片")

            # ========== 步骤 3: 文字转语音 ==========
            logger.info("步骤 3/6: 生成语音...")
            audio_base64 = await tts_service.text_to_speech(
                text=biography.content,
                voice="xiaomei"  # 使用温柔的女声
            )
            result.audio_url = f"data:audio/mp3;base64,{audio_base64[:100]}..."  # 截断显示
            logger.info("语音生成完成")

            # ========== 步骤 4: 创建视频草稿 ==========
            logger.info("步骤 4/6: 创建视频草稿...")
            draft_result = await jianying_service.create_draft(
                title=biography.title,
                content=biography.content,
                audio_base64=audio_base64,
                images=[img.url for img in result.images]
            )
            draft_id = draft_result.get("draft_id", "")
            logger.info(f"视频草稿创建完成: {draft_id}")

            # ========== 步骤 5: 添加字幕 ==========
            logger.info("步骤 5/6: 添加字幕...")
            caption_result = await jianying_service.add_captions(draft_id, biography.content)
            logger.info("字幕添加完成")

            # ========== 步骤 6: 添加素材 ==========
            logger.info("步骤 6/6: 添加素材...")
            material_result = await jianying_service.add_materials(
                draft_id,
                [img.url for img in result.images]
            )
            logger.info("素材添加完成")

            # 构建视频结果
            result.video = VideoResult(
                draft_id=draft_id,
                status="completed",
                video_path=draft_result.get("video_path"),
                video_url=draft_result.get("video_url"),
                audio_url=result.audio_url,
                images=[img.url for img in result.images]
            )

            result.success = True
            result.execution_time = time.time() - start_time

            logger.info(f"工作流执行完成，耗时: {result.execution_time:.2f}秒")

        except Exception as e:
            logger.error(f"工作流执行失败: {str(e)}")
            result.error = str(e)
            result.success = False

        return result

    async def execute_steps(self, request: BiographyRequest) -> Dict[str, Any]:
        """
        分步执行工作流，返回每一步的结果

        适用于需要查看中间结果的场景

        Args:
            request: 传记请求

        Returns:
            每一步的执行结果
        """
        steps = {}
        step_start = time.time()

        try:
            # 步骤 1: 生成传记
            step_start = time.time()
            biography_data = await llm_service.generate_biography(request.title)
            steps["generate_biography"] = {
                "success": True,
                "data": biography_data,
                "duration": time.time() - step_start
            }

            # 步骤 2: 搜索图片
            step_start = time.time()
            images = await search_service.search_images(request.title, count=4)
            steps["search_images"] = {
                "success": True,
                "data": images,
                "duration": time.time() - step_start
            }

            # 步骤 3: 文字转语音
            step_start = time.time()
            audio = await tts_service.text_to_speech(
                text=biography_data.get("content", ""),
                voice="xiaomei"
            )
            steps["text_to_speech"] = {
                "success": True,
                "data": {"audio_length": len(audio)},
                "duration": time.time() - step_start
            }

            # 步骤 4: 创建视频
            step_start = time.time()
            draft = await jianying_service.create_draft(
                title=biography_data.get("title", request.title),
                content=biography_data.get("content", ""),
                audio_base64=audio,
                images=[img.get("url") for img in images]
            )
            steps["create_video"] = {
                "success": True,
                "data": draft,
                "duration": time.time() - step_start
            }

            steps["status"] = "completed"

        except Exception as e:
            steps["status"] = "failed"
            steps["error"] = str(e)

        return steps


# 工作流单例
biography_workflow = BiographyWorkflow()
