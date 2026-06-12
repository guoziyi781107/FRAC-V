# FRACV_Lib/__init__.py
"""
FRAC-V 核心算法库初始化
包含：分形引擎、报告生成逻辑及依赖检查
"""

__version__ = "2.2-RC"
__author__ = "FRAC-V Team"

import logging

# 1. 核心类暴露
# 这样主程序可以直接写 from FRACV_Lib import FractalEngine
try:
    from .FractalEngine import FractalEngine
    from .ReportGenerator import ReportGenerator
except ImportError as e:
    logging.error(f"FRAC-V 核心组件加载失败: {e}")

# 2. 依赖环境检查
def check_dependencies():
    """
    检查 Slicer Python 环境中是否安装了必要的第三方库
    """
    import importlib.util
    required_libs = ["pandas", "xlsxwriter", "numpy"]
    missing_libs = []
    
    for lib in required_libs:
        if importlib.util.find_spec(lib) is None:
            missing_libs.append(lib)
            
    return missing_libs

# 3. 日志配置
def setup_logging():
    logger = logging.getLogger("FRAC-V")
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)

# 自动运行日志设置
setup_logging()