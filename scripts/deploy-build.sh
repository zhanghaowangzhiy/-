#!/bin/bash
# 部署构建脚本 - 历史人物传记视频生成服务

set -e

# 项目根目录
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

cd "$PROJECT_DIR"

echo "开始构建..."
echo "项目目录: $PROJECT_DIR"

# 检查虚拟环境
if [ ! -d ".venv" ]; then
    echo "创建虚拟环境..."
    uv venv .venv
fi

# 激活虚拟环境并安装依赖
source .venv/bin/activate
uv pip install -r requirements.txt

echo "构建完成"
