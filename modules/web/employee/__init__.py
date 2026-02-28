"""
PC端员工模块初始化
"""

from .employee_routes import bp
from .config import MODULE_CONFIG

__all__ = ['bp', 'MODULE_CONFIG']
