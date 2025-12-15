"""pytest配置文件"""

import sys
import os

# 添加src目录到Python路径，这样所有测试文件都可以直接导入src模块
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
