"""
微信用户模块初始化
"""

from .weuser_routes import bp
from .config import MODULE_CONFIG

__all__ = ['bp', 'MODULE_CONFIG']
