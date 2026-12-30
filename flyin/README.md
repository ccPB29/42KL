# 创建虚拟环境
python3 -m venv .venv

# 激活虚拟环境 
source .venv/bin/activate

# 记录依赖及版本
pip freeze > requirements.txt

deactivate

针对 @dataclass：
- 带类型注解的普通字段，默认既是实例属性，也是初始化参数。
- 不希望成为初始化参数，使用 field(init=False)。
- 写了默认值，创建对象时就可以省略该参数。
- 没写默认值，就必须传入该参数（普通初始化字段）。
- 字典、列表、集合需要默认值时，使用 field(default_factory=...)

地图文件
    ↓
Parser
    ↓
Graph（地图）
    ↓
Pathfinder（怎么走）
    ↓
Scheduler（什么时候走）
    ↓
Simulation（执行移动）
    ↓
Visualizer（展示结果）