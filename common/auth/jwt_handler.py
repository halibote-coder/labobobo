"""
JWT处理函数
"""

import os
import logging
import jwt

from config.database import BaseMySql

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
        jwt_secret = os.getenv('JWT_SECRET', 'jwt-secret-key')
        data = jwt.decode(token, jwt_secret, algorithms=["HS256"])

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
