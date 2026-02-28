"""
管理员仪表盘模块初始化
"""

from .admin_dashboard_routes import bp
from .config import MODULE_CONFIG

__all__ = ['bp', 'MODULE_CONFIG']
