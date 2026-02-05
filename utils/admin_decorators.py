from functools import wraps
from flask import jsonify, session


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_id' not in session:
            return jsonify({
                'code': 401,
                'message': '未授权访问'
            }), 401
        return f(*args, **kwargs)
    return decorated_function
