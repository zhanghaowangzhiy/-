# 历史人物传记视频生成服务

## 项目概述

基于 Coze 工作流实现的 AI 历史人物传记视频生成服务。用户输入历史人物名称，系统自动完成：
1. AI 生成传记内容（DeepSeek）
2. 搜索相关历史图片
3. 文字转语音（TTS）
4. 视频合成（剪映API）

## 技术栈

- **框架**: FastAPI + Uvicorn
- **语言**: Python 3.11+
- **依赖管理**: uv
- **AI 服务**: DeepSeek API
- **视频服务**: 剪映 API
- **语音服务**: 阿里云 TTS（可配置）

## 目录结构

```
/workspace/projects/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI 入口
│   ├── config.py            # 配置管理
│   ├── models.py             # 数据模型
│   ├── test.py               # 测试脚本
│   └── workflow/
│       ├── __init__.py
│       ├── generator.py      # 工作流编排器
│       ├── llm.py            # DeepSeek 调用
│       ├── search.py         # 图片搜索
│       ├── tts.py            # 语音合成
│       └── video.py          # 剪映API
├── scripts/
│   └── start.sh              # 启动脚本
├── requirements.txt
├── .env.example              # 环境变量模板
└── .coze                     # Coze 项目配置
```

## 核心 API

| 接口 | 方法 | 描述 |
|------|------|------|
| `/` | GET | 服务首页 |
| `/health` | GET | 健康检查 |
| `/api/biography/generate` | POST | 生成传记视频（同步） |
| `/api/biography/generate-stream` | POST | 异步生成 |
| `/api/biography/status/{task_id}` | GET | 查询任务状态 |
| `/api/biography/steps` | GET | 工作流步骤说明 |

## 运行与预览

### 启动服务

```bash
cd /workspace/projects
uv venv .venv
source .venv/bin/activate
uv pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload
```

### 测试 API

```bash
# 生成武则天传记
curl -X POST http://localhost:8080/api/biography/generate \
  -H "Content-Type: application/json" \
  -d '{"title": "武则天"}'
```

## 环境配置

复制 `.env.example` 为 `.env` 并配置以下 API Key：

| 变量 | 必需 | 描述 |
|------|------|------|
| `DEEPSEEK_API_KEY` | 是 | DeepSeek API 密钥 |
| `JIANYING_API_KEY` | 否 | 剪映 API 密钥（模拟模式可用） |
| `TTS_API_KEY` | 否 | 语音合成 API（模拟模式可用） |

## 工作流节点映射

| Coze 节点 | 本项目模块 | 功能 |
|-----------|-----------|------|
| 开始 | `BiographyRequest` | 输入人物名称 |
| LLM (DeepSeek-V3) | `llm.py` | 生成传记 JSON |
| 搜索 | `search.py` | 查找配图 |
| 文字转语音 | `tts.py` | 生成音频 |
| 批量生成图片 | `video.py` | 创建视频素材 |
| 创建视频草稿 | `video.py` | 剪映 API |
| 添加字幕 | `video.py` | 添加字幕 |
| 结束 | `WorkflowResult` | 输出结果 |

## 注意事项

1. 当前 API 服务默认使用**模拟模式**，配置真实 API Key 后可生成完整视频
2. 服务端口为 **8080**（不是 9000）
3. 使用 `uv` 管理 Python 依赖
