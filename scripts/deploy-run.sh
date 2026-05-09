#!/bin/bash
# 部署运行脚本 - 历史人物传记视频生成服务

set -e

# 项目根目录
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

cd "$PROJECT_DIR"

# 激活虚拟环境
source .venv/bin/activate

# 启动服务（端口固定为 5000）
echo "启动服务，监听端口 5000..."
uvicorn app.main:app --host 0.0.0.0 --port 5000
