"""
JWT处理函数
"""

import logging
import jwt

from config.database import BaseMySql
from config import JWT_SECRET

logger = logging.getLogger(__name__)


def verify_token(token):
    """
    验证JWT Token

    Args:
        token: JWT Token

    Returns:
        用户信息
    """
    try:
        data = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])

        db = BaseMySql()
        user = db.select_one('users', where='id = %s', where_params=(data['user_id'],))

        if not user:
            return None

        return {
            'id': user['id'],
            'username': user['username'],
            'email': user['email']
        }
    except Exception as e:
        logger.error(f"验证Token失败: {e}")
        return None
