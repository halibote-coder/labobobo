"""
管理员管理模块初始化
"""

from .admin_admins_routes import bp
from .config import MODULE_CONFIG

__all__ = ['bp', 'MODULE_CONFIG']
