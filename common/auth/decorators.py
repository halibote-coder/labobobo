"""
认证装饰器
"""

from functools import wraps
from flask import request, jsonify

from common.auth.jwt_handler import verify_token


def token_required(f):
    """
    Token认证装饰器

    Args:
        f: 被装饰的函数

    Returns:
        装饰后的函数
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None

        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            if auth_header.startswith('Bearer '):
                token = auth_header.split(" ")[1]

        if not token:
            token = request.args.get('token')

        if not token:
            return jsonify({'code': 401, 'message': 'Token is missing!'}), 401

        current_user = verify_token(token)
        if not current_user:
            return jsonify({'code': 401, 'message': 'Token is invalid!'}), 401

        return f(current_user, *args, **kwargs)

    return decorated
