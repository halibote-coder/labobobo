import datetime
import os
import random
import string
from functools import wraps
import requests
import json

import jwt
from flask import Blueprint, request, jsonify, render_template, redirect, url_for, session
from flask_bcrypt import Bcrypt

from core.config import BaseMySql
from config import WECHAT_APPID, WECHAT_APPSECRET, WECHAT_REDIRECT_URI
from utils.email import email_sender

app = Blueprint('auth', __name__, url_prefix='/auth')
bcrypt = Bcrypt()
db = BaseMySql()

def generate_token(length=32):
    """生成随机令牌"""
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

def get_token_expiry():
    """获取令牌过期时间（24小时后）"""
    return datetime.datetime.utcnow() + datetime.timedelta(hours=24)

# 微信登录配置已从config.py导入
# 注意：WECHAT_REDIRECT_URI必须与微信开放平台上配置的授权回调域名一致
# 并且必须是公网可访问的域名，不能使用localhost


def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            if auth_header.startswith('Bearer '):
                token = auth_header.split(" ")[1]

        if not token:
            return jsonify({'code': 401, 'message': 'Token is missing!'}), 401

        try:
            jwt_secret_key = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key'
            data = jwt.decode(token, jwt_secret_key, algorithms=["HS256"])
            current_user = db.query_one('SELECT * FROM users WHERE id = %s', (data['user_id'],))
        except Exception as e:
            return jsonify({'code': 401, 'message': 'Token is invalid!'}), 401

        return f(current_user, *args, **kwargs)

    return decorated


@app.route('/signup')
def signup():
    return render_template('signup.html')


@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()

    if not data or not data.get('username') or not data.get('email') or not data.get('password'):
        return jsonify({'message': 'Missing required fields!'}), 400

    username_exists = db.count('users', 'username = %s', (data['username'],))
    if username_exists:
        return jsonify({'message': 'Username already exists!'}), 400

    useremail_exists = db.count('users', 'email = %s', (data['email'],))
    if useremail_exists:
        return jsonify({'message': 'Email already exists!'}), 400

    hashed_password = bcrypt.generate_password_hash(data['password']).decode('utf-8')
    
    # 生成邮箱验证令牌
    verification_token = generate_token()
    token_expires_at = get_token_expiry()

    user = {
        'username': data['username'],
        'email': data['email'],
        'password_hash': hashed_password,
        'email_verified': False,
        'verification_token': verification_token,
        'token_expires_at': token_expires_at
    }

    user_id = db.insert('users', user)
    if not user_id:
        return jsonify({'message': 'Failed to create user!'}), 500
    
    # 发送邮箱验证邮件
    try:
        email_sender.send_verification_email(data['email'], verification_token)
        print(f"邮箱验证邮件已发送至: {data['email']}")
    except Exception as e:
        print(f"发送验证邮件失败: {str(e)}")

    return jsonify({'message': 'User created successfully! 请检查邮箱进行验证。'}), 201


@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()

    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'message': 'Missing credentials!'}), 400
    username = data['username']
    user = db.query_one('SELECT * FROM users WHERE username = %s', (username))

    if not user or not bcrypt.check_password_hash(user['password_hash'], data['password']):
        return jsonify({'message': 'Invalid credentials!'}), 401

    jwt_secret_key = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key'
    token = jwt.encode({
        'user_id': user['id'],
        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
    }, jwt_secret_key)

    # 记录登录成就
    try:
        from frontend.achievements import record_login_achievement
        record_login_achievement(user['id'])
    except Exception as e:
        print(f"记录登录成就失败: {str(e)}")

    return jsonify({
        'token': token,
        'user': {
            'id': user['id'],
            'username': user['username'],
            'email': user['email']
        }
    }), 200


@app.route('/wechat/login')
def wechat_login():
    """微信登录 - 生成二维码"""
    if not WECHAT_APPID:
        return jsonify({'message': '微信APPID未配置'}), 500
    
    # 生成微信授权URL
    import urllib.parse
    encoded_redirect_uri = urllib.parse.quote(WECHAT_REDIRECT_URI, safe='')
    # 网站应用登录使用snsapi_login
    auth_url = f"https://open.weixin.qq.com/connect/qrconnect?appid={WECHAT_APPID}&redirect_uri={encoded_redirect_uri}&response_type=code&scope=snsapi_login&state=STATE#wechat_redirect"
    
    return jsonify({'auth_url': auth_url}), 200


@app.route('/wechat/callback')
def wechat_callback():
    """微信回调处理"""
    code = request.args.get('code')
    state = request.args.get('state')
    
    if not code:
        return jsonify({'message': '获取code失败'}), 400
    
    print(f"微信回调参数: code={code}, state={state}")
    print(f"使用的APPID: {WECHAT_APPID}")
    print(f"使用的APPSECRET: {WECHAT_APPSECRET}")
    
    # 获取access_token
    token_url = f"https://api.weixin.qq.com/sns/oauth2/access_token?appid={WECHAT_APPID}&secret={WECHAT_APPSECRET}&code={code}&grant_type=authorization_code"
    print(f"获取access_token的URL: {token_url}")
    
    try:
        response = requests.get(token_url, timeout=10)
        print(f"获取access_token的响应: {response.text}")
        data = response.json()
        
        if 'errcode' in data:
            error_msg = f'获取access_token失败: {data.get("errmsg")}，错误码: {data.get("errcode")}'
            print(error_msg)
            return jsonify({'message': error_msg}), 400
        
        access_token = data.get('access_token')
        openid = data.get('openid')
        print(f"获取到的access_token: {access_token}")
        print(f"获取到的openid: {openid}")
        
        # 获取用户信息
        userinfo_url = f"https://api.weixin.qq.com/sns/userinfo?access_token={access_token}&openid={openid}&lang=zh_CN"
        print(f"获取用户信息的URL: {userinfo_url}")
        userinfo_response = requests.get(userinfo_url, timeout=10)
        print(f"获取用户信息的响应: {userinfo_response.text}")
        userinfo = userinfo_response.json()
        
        if 'errcode' in userinfo:
            error_msg = f'获取用户信息失败: {userinfo.get("errmsg")}，错误码: {userinfo.get("errcode")}'
            print(error_msg)
            return jsonify({'message': error_msg}), 400
        
        # 检查用户是否已存在
        existing_user = db.query_one('SELECT * FROM users WHERE wechat_openid = %s', (openid,))
        
        if existing_user:
            # 用户已存在，直接登录
            user_id = existing_user['id']
        else:
            # 创建新用户
            username = f"wechat_{openid[:8]}"
            nickname = userinfo.get('nickname', username)
            email = f"wechat_{openid}@example.com"
            
            # 生成随机密码
            import random
            import string
            password = ''.join(random.choices(string.ascii_letters + string.digits, k=12))
            hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
            
            user = {
                'username': username,
                'email': email,
                'password_hash': hashed_password,
                'wechat_openid': openid,
                'wechat_nickname': nickname
            }
            
            user_id = db.insert('users', user)
            if not user_id:
                return jsonify({'message': '创建用户失败'}), 500
        
        # 生成JWT token
        jwt_secret_key = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key'
        token = jwt.encode({
            'user_id': user_id,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
        }, jwt_secret_key)
        
        # 记录登录成就
        try:
            from frontend.achievements import record_login_achievement
            record_login_achievement(user_id)
        except Exception as e:
            print(f"记录登录成就失败: {str(e)}")
        
        # 获取用户信息
        user = db.query_one('SELECT * FROM users WHERE id = %s', (user_id,))
        
        # 重定向到首页并携带token
        return redirect(f"/?token={token}&user_id={user_id}")
        
    except Exception as e:
        return jsonify({'message': f'微信登录失败: {str(e)}'}), 500


@app.route('/wechat/qrcode')
def wechat_qrcode():
    """显示微信登录二维码"""
    return render_template('wechat_qrcode.html')


@app.route('/verify_email')
def verify_email():
    """验证邮箱"""
    token = request.args.get('token')
    
    if not token:
        return render_template('message.html', message='验证链接无效！', type='error')
    
    try:
        # 查找匹配的用户
        user = db.query_one('SELECT * FROM users WHERE verification_token = %s AND token_expires_at > %s', 
                          (token, datetime.datetime.utcnow()))
        
        if not user:
            return render_template('message.html', message='验证链接已过期或无效！', type='error')
        
        # 更新用户邮箱验证状态
        db.update('users', {'email_verified': True, 'verification_token': None, 'token_expires_at': None}, 
                 'id = %s', (user['id'],))
        
        return render_template('message.html', message='邮箱验证成功！您现在可以登录了。', type='success')
    except Exception as e:
        print(f"邮箱验证失败: {str(e)}")
        return render_template('message.html', message='邮箱验证失败，请稍后重试。', type='error')


@app.route('/forgot_password')
def forgot_password():
    """忘记密码页面"""
    return render_template('forgot_password.html')


@app.route('/request_reset', methods=['POST'])
def request_reset():
    """请求密码重置"""
    data = request.get_json()
    
    if not data or not data.get('email'):
        return jsonify({'message': '请输入邮箱地址！'}), 400
    
    email = data['email']
    
    # 查找用户
    user = db.query_one('SELECT * FROM users WHERE email = %s', (email,))
    
    if not user:
        return jsonify({'message': '该邮箱未注册！'}), 404
    
    # 生成密码重置令牌
    reset_token = generate_token()
    token_expires_at = get_token_expiry()
    
    # 更新用户的重置令牌和过期时间
    db.update('users', {'reset_token': reset_token, 'token_expires_at': token_expires_at}, 
             'id = %s', (user['id'],))
    
    # 发送密码重置邮件
    try:
        email_sender.send_reset_password_email(email, reset_token)
        print(f"密码重置邮件已发送至: {email}")
        return jsonify({'message': '密码重置邮件已发送，请检查邮箱！'}), 200
    except Exception as e:
        print(f"发送密码重置邮件失败: {str(e)}")
        return jsonify({'message': '发送邮件失败，请稍后重试！'}), 500


@app.route('/reset_password')
def reset_password():
    """重置密码页面"""
    token = request.args.get('token')
    
    if not token:
        return render_template('message.html', message='重置链接无效！', type='error')
    
    # 验证令牌
    user = db.query_one('SELECT * FROM users WHERE reset_token = %s AND token_expires_at > %s', 
                      (token, datetime.datetime.utcnow()))
    
    if not user:
        return render_template('message.html', message='重置链接已过期或无效！', type='error')
    
    return render_template('reset_password.html', token=token)


@app.route('/update_password', methods=['POST'])
def update_password():
    """更新密码"""
    data = request.get_json()
    
    if not data or not data.get('token') or not data.get('password'):
        return jsonify({'message': '缺少必要参数！'}), 400
    
    token = data['token']
    password = data['password']
    
    # 验证令牌
    user = db.query_one('SELECT * FROM users WHERE reset_token = %s AND token_expires_at > %s', 
                      (token, datetime.datetime.utcnow()))
    
    if not user:
        return jsonify({'message': '重置链接已过期或无效！'}), 400
    
    # 哈希新密码
    hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
    
    # 更新密码并清除重置令牌
    db.update('users', {'password_hash': hashed_password, 'reset_token': None, 'token_expires_at': None}, 
             'id = %s', (user['id'],))
    
    return jsonify({'message': '密码重置成功！您现在可以登录了。'}), 200
