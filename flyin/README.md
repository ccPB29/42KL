# 创建虚拟环境
python3 -m venv .venv

# 激活虚拟环境
source .venv/bin/activate

# 记录依赖及版本
pip freeze > requirements.txt

deactivate