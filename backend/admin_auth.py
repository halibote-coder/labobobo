import hashlib
import secrets
import datetime
import jwt
from datetime import datetime as dt, timedelta
from flask import Blueprint, request, jsonify, render_template, session
from core.config import BaseMySql

app = Blueprint('admin_auth', __name__, url_prefix='/admin/auth')
db = BaseMySql()

SECRET_KEY = 'your-secret-key-change-in-production'


def generate_salt():
    """生成随机盐值"""
    return secrets.token_hex(16)


def hash_password(password, salt):
    """使用SHA256加密密码（与前台不同）"""
    salted_password = password + salt
    return hashlib.sha256(salted_password.encode('utf-8')).hexdigest()


def verify_password(password, hashed_password, salt):
    """验证密码"""
    
    return hash_password(password, salt) == hashed_password


@app.route('/login', methods=['GET', 'POST'])
def login():
    """后台登录"""

    if request.method == 'GET':
        return render_template('admin/login.html')
    
    if request.method == 'POST':
        try:
            data = request.get_json()
            username = data.get('username', '')
            password = data.get('password', '')
            
            if not username or not password:
                return jsonify({
                    'code': 400,
                    'message': '用户名和密码不能为空'
                }), 400
            
            query = 'SELECT id, username, password, salt, role, status FROM system_users WHERE username = %s'
            user = db.query_one(query, (username,))
            
            if not user:
                return jsonify({
                    'code': 401,
                    'message': '用户名或密码错误'
                }), 401
            
            if user['status'] != 'active':
                return jsonify({
                    'code': 403,
                    'message': '账号已被禁用'
                }), 403


            if not verify_password(password, user['password'], user['salt']):
                return jsonify({
                    'code': 401,
                    'message': '用户名或密码错误'
                }), 401
            
            token = jwt.encode({
                'user_id': user['id'],
                'username': user['username'],
                'role': user['role'],
                'exp': dt.utcnow() + timedelta(days=7)
            }, SECRET_KEY, algorithm='HS256')
            
            return jsonify({
                'code': 0,
                'message': '登录成功',
                'data': {
                    'token': token,
                    'user': {
                        'id': user['id'],
                        'username': user['username'],
                        'role': user['role']
                    }
                }
            })
        except Exception as e:
            return jsonify({
                'code': 500,
                'message': f'登录失败: {str(e)}'
            }), 500


@app.route('/logout', methods=['POST'])
def logout():
    """后台登出"""
    session.clear()
    return jsonify({
        'code': 0,
        'message': '登出成功'
    })


@app.route('/check', methods=['GET'])
def check():
    """检查登录状态"""
    auth_header = request.headers.get('Authorization')
    
    if not auth_header:
        return jsonify({
            'code': 401,
            'message': '未登录'
        }), 401
    
    try:
        token = auth_header.split(' ')[1] if auth_header.startswith('Bearer ') else auth_header
        
        payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        
        query = 'SELECT id, username, role, status FROM system_users WHERE id = %s'
        user = db.query_one(query, (payload['user_id'],))
        
        if not user:
            return jsonify({
                'code': 401,
                'message': '用户不存在'
            }), 401
        
        if user['status'] != 'active':
            return jsonify({
                'code': 403,
                'message': '账号已被禁用'
            }), 403
        
        return jsonify({
            'code': 0,
            'message': '已登录',
            'data': {
                'id': user['id'],
                'username': user['username'],
                'role': user['role']
            }
        })
    except jwt.ExpiredSignatureError:
        return jsonify({
            'code': 401,
            'message': '登录已过期'
        }), 401
    except jwt.InvalidTokenError:
        return jsonify({
            'code': 401,
            'message': '未登录'
        }), 401
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'检查登录状态失败: {str(e)}'
        }), 500
