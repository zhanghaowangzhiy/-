#!/bin/bash
# 启动历史人物传记视频生成服务

# 使用 uv 管理 Python 环境
cd /workspace/projects

# 检查虚拟环境
if [ ! -d ".venv" ]; then
    echo "创建虚拟环境..."
    uv venv .venv
fi

# 激活虚拟环境并安装依赖
source .venv/bin/activate
uv pip install -r requirements.txt

# 复制环境变量文件（如果不存在）
if [ ! -f .env ]; then
    cp .env.example .env
    echo "已创建 .env 文件，请编辑配置 API Key"
fi

# 启动服务
echo "启动服务..."
uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload
