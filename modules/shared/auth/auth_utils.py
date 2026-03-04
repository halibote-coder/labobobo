"""
共享认证工具模块
"""

import functools
from flask import request, jsonify
import jwt
from datetime import datetime, timedelta
from config.database import BaseMySql


def token_required(f):
    """JWT令牌验证装饰器"""
    @functools.wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(' ')[1]
            except IndexError:
                return jsonify({'code': 401, 'message': '令牌格式错误'}), 401
        
        if not token:
            return jsonify({'code': 401, 'message': '缺少认证令牌'}), 401
        
        try:
            from config import JWT_SECRET
            data = jwt.decode(token, JWT_SECRET, algorithms=['HS256'])
            
            db = BaseMySql()
            user = db.select_one('users', where='id = %s', where_params=(data['user_id'],))
            
            if not user:
                return jsonify({'code': 401, 'message': '用户不存在'}), 401
            
            current_user = {
                'id': user['id'],
                'username': user['username'],
                'email': user.get('email', ''),
                'avatar': user.get('avatar', '')
            }
            
        except jwt.ExpiredSignatureError:
            return jsonify({'code': 401, 'message': '令牌已过期'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'code': 401, 'message': '无效令牌'}), 401
        except Exception as e:
            return jsonify({'code': 401, 'message': f'令牌验证失败: {str(e)}'}), 401
        
        return f(current_user, *args, **kwargs)
    
    return decorated
