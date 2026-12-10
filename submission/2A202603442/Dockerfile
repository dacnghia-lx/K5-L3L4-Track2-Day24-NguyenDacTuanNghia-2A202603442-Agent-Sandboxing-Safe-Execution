FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends nodejs npm bubblewrap socat ripgrep && npm install -g @anthropic-ai/sandbox-runtime@0.0.83 && rm -rf /var/lib/apt/lists/*
WORKDIR /lab
