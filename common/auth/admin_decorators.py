from functools import wraps
from flask import jsonify, request
import jwt

SECRET_KEY = 'your-secret-key-change-in-production'


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        
        if not auth_header:
            return jsonify({
                'code': 401,
                'message': '未授权访问'
            }), 401
        
        try:
            token = auth_header.split(' ')[1] if auth_header.startswith('Bearer ') else auth_header
            
            payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
            
            return f(*args, **kwargs)
        except jwt.ExpiredSignatureError:
            return jsonify({
                'code': 401,
                'message': '登录已过期'
            }), 401
        except jwt.InvalidTokenError:
            return jsonify({
                'code': 401,
                'message': '未授权访问'
            }), 401
        except Exception as e:
            return jsonify({
                'code': 401,
                'message': '未授权访问'
            }), 401
    return decorated_function
