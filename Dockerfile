# ========================================
# AI珠宝电商内容Agent - Dockerfile
# 基于Node镜像的生产环境镜像（使用本地已有镜像）
# ========================================

# 使用本地已有的Node镜像作为基础
FROM node:20-alpine

# 设置工作目录
WORKDIR /app

# 设置环境变量
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_INDEX_URL=https://mirrors.aliyun.com/pypi/simple/ \
    PIP_TRUSTED_HOST=mirrors.aliyun.com

# 更新apk并安装Python 3和必要工具
RUN apk update && apk add --no-cache \
    python3 \
    python3-dev \
    py3-pip \
    build-base \
    && rm -rf /var/cache/apk/*

# 创建虚拟环境
RUN python3 -m venv /app/venv

# 激活虚拟环境并安装依赖
COPY requirements.txt .
RUN /app/venv/bin/pip install --upgrade pip && \
    /app/venv/bin/pip install --no-cache-dir -r requirements.txt

# 复制项目文件
COPY . .

# 创建必要的目录
RUN mkdir -p data logs

# 暴露端口（Streamlit默认端口）
EXPOSE 8501

# 设置启动命令（使用虚拟环境中的Python）
CMD ["/app/venv/bin/streamlit", "run", "frontend/app.py", "--server.address=0.0.0.0", "--server.port=8501"]
