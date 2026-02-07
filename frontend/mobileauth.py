# mobileauth.py - 手机端认证API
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

app = Blueprint('mobileauth', __name__, url_prefix='/mobileauth')
bcrypt = Bcrypt()
db = BaseMySql()


def generate_token(length=32):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))


def get_token_expiry():
    return datetime.datetime.utcnow() + datetime.timedelta(hours=24)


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

@app.route('/auth')
def signup():
    return render_template('mobile_auth.html')

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()

    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'code': 400, 'message': 'Missing credentials!'}), 400
    username = data['username']
    user = db.query_one('SELECT * FROM users WHERE username = %s', (username,))

    if not user or not bcrypt.check_password_hash(user['password_hash'], data['password']):
        return jsonify({'code': 401, 'message': 'Invalid credentials!'}), 401

    jwt_secret_key = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key'
    token = jwt.encode({
        'user_id': user['id'],
        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
    }, jwt_secret_key)

    try:
        from frontend.achievements import record_login_achievement
        record_login_achievement(user['id'])
    except Exception as e:
        print(f"记录登录成就失败: {str(e)}")

    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {
            'token': token,
            'user': {
                'id': user['id'],
                'username': user['username'],
                'email': user['email']
            }
        }
    }), 200


@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()

    if not data or not data.get('username') or not data.get('email') or not data.get('password'):
        return jsonify({'code': 400, 'message': 'Missing required fields!'}), 400

    username_exists = db.count('users', 'username = %s', (data['username'],))
    if username_exists:
        return jsonify({'code': 400, 'message': 'Username already exists!'}), 400

    useremail_exists = db.count('users', 'email = %s', (data['email'],))
    if useremail_exists:
        return jsonify({'code': 400, 'message': 'Email already exists!'}), 400

    hashed_password = bcrypt.generate_password_hash(data['password']).decode('utf-8')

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
        return jsonify({'code': 500, 'message': 'Failed to create user!'}), 500

    try:
        email_sender.send_verification_email(data['email'], verification_token)
        print(f"邮箱验证邮件已发送至: {data['email']}")
    except Exception as e:
        print(f"发送验证邮件失败: {str(e)}")

    return jsonify({
        'code': 0,
        'message': 'User created successfully! 请检查邮箱进行验证。',
        'data': {'user_id': user_id}
    }), 201


@app.route('/wechat/login', methods=['POST'])
def wechat_login():
    if not WECHAT_APPID:
        return jsonify({'code': 500, 'message': '微信APPID未配置'}), 500

    data = request.get_json()
    code = data.get('code')

    if not code:
        return jsonify({'code': 400, 'message': '获取code失败'}), 400

    print(f"微信登录参数: code={code}")
    print(f"使用的APPID: {WECHAT_APPID}")
    print(f"使用的APPSECRET: {WECHAT_APPSECRET}")

    token_url = f"https://api.weixin.qq.com/sns/oauth2/access_token?appid={WECHAT_APPID}&secret={WECHAT_APPSECRET}&code={code}&grant_type=authorization_code"
    print(f"获取access_token的URL: {token_url}")

    try:
        response = requests.get(token_url, timeout=10)
        print(f"获取access_token的响应: {response.text}")
        data = response.json()

        if 'errcode' in data:
            error_msg = f'获取access_token失败: {data.get("errmsg")}，错误码: {data.get("errcode")}'
            print(error_msg)
            return jsonify({'code': 400, 'message': error_msg}), 400

        access_token = data.get('access_token')
        openid = data.get('openid')
        print(f"获取到的access_token: {access_token}")
        print(f"获取到的openid: {openid}")

        userinfo_url = f"https://api.weixin.qq.com/sns/userinfo?access_token={access_token}&openid={openid}&lang=zh_CN"
        print(f"获取用户信息的URL: {userinfo_url}")
        userinfo_response = requests.get(userinfo_url, timeout=10)
        print(f"获取用户信息的响应: {userinfo_response.text}")
        userinfo = userinfo_response.json()

        if 'errcode' in userinfo:
            error_msg = f'获取用户信息失败: {userinfo.get("errmsg")}，错误码: {userinfo.get("errcode")}'
            print(error_msg)
            return jsonify({'code': 400, 'message': error_msg}), 400

        existing_user = db.query_one('SELECT * FROM users WHERE wechat_openid = %s', (openid,))

        if existing_user:
            user_id = existing_user['id']
        else:
            username = f"wechat_{openid[:8]}"
            nickname = userinfo.get('nickname', username)
            email = f"wechat_{openid}@example.com"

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
                return jsonify({'code': 500, 'message': '创建用户失败'}), 500

        jwt_secret_key = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key'
        token = jwt.encode({
            'user_id': user_id,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
        }, jwt_secret_key)

        try:
            from frontend.achievements import record_login_achievement
            record_login_achievement(user_id)
        except Exception as e:
            print(f"记录登录成就失败: {str(e)}")

        user = db.query_one('SELECT * FROM users WHERE id = %s', (user_id,))

        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'token': token,
                'user': {
                    'id': user['id'],
                    'username': user['username'],
                    'email': user['email']
                }
            }
        }), 200

    except Exception as e:
        return jsonify({'code': 500, 'message': f'微信登录失败: {str(e)}'}), 500
