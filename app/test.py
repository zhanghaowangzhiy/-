"""测试模块"""
import asyncio
from app.models import BiographyRequest
from app.workflow.generator import biography_workflow


async def test_workflow():
    """测试完整工作流"""
    request = BiographyRequest(
        title="武则天",
        mihe_key="test"
    )

    print("开始测试工作流...")
    result = await biography_workflow.execute(request)

    print(f"执行结果: {result.success}")
    if result.biography:
        print(f"标题: {result.biography.title}")
        print(f"内容预览: {result.biography.content[:100]}...")
    print(f"图片数量: {len(result.images)}")
    if result.video:
        print(f"视频草稿ID: {result.video.draft_id}")
    if result.error:
        print(f"错误: {result.error}")


if __name__ == "__main__":
    asyncio.run(test_workflow())
