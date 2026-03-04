"""
管理员动态管理模块初始化
"""

from .admin_moods_routes import bp
from .config import MODULE_CONFIG

__all__ = ['bp', 'MODULE_CONFIG']
