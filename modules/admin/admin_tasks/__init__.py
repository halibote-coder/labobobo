"""
管理员任务管理模块初始化
"""

from .admin_tasks_routes import bp
from .config import MODULE_CONFIG

__all__ = ['bp', 'MODULE_CONFIG']
