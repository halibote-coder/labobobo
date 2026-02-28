"""
管理员认证模块初始化
"""

from .admin_auth_routes import bp
from .config import MODULE_CONFIG

__all__ = ['bp', 'MODULE_CONFIG']
