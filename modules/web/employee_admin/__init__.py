"""
员工管理模块初始化
"""

from .employee_admin_routes import bp
from .config import MODULE_CONFIG

__all__ = ['bp', 'MODULE_CONFIG']
