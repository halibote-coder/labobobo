"""
PC端消息模块初始化
"""

from .messages_routes import bp
from .config import MODULE_CONFIG

__all__ = ['bp', 'MODULE_CONFIG']
