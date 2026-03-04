"""
PC端商城模块初始化
"""

from .shop_routes import bp
from .config import MODULE_CONFIG

__all__ = ['bp', 'MODULE_CONFIG']
