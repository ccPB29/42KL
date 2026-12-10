export UV_PROJECT_ENVIRONMENT="/var/tmp/$(id -un)/cmm-venv"
export UV_CACHE_DIR="/var/tmp/$(id -un)/uv-cache"
export HF_HOME="/var/tmp/$(id -un)/huggingface"

mkdir -p "$UV_PROJECT_ENVIRONMENT" "$UV_CACHE_DIR" "$HF_HOME"

uv sync

du -sh "$UV_PROJECT_ENVIRONMENT"
du -sh "$UV_CACHE_DIR"
du -sh "$HF_HOME"