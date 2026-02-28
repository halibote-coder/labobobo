"""
微信API模块初始化
"""

from .wechatapi_routes import bp
from .config import MODULE_CONFIG

__all__ = ['bp', 'MODULE_CONFIG']
