# app.py - Flask 主应用
from flask import Flask, request, jsonify,Blueprint,current_app
from flask_cors import CORS
import jwt
import requests
from datetime import datetime, timedelta
import hashlib
import base64
import json
from Crypto.Cipher import AES
import logging
from functools import wraps
import os
from dotenv import load_dotenv

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Blueprint('weuser', __name__, url_prefix='/weuser')
user_sessions = {}
user_info_store = {}

# 工具函数
class WeChatUtils:
    @staticmethod
    def decrypt_data(encrypted_data, iv, session_key):
        """解密微信加密数据"""
        try:
            # base64解码
            session_key = base64.b64decode(session_key)
            encrypted_data = base64.b64decode(encrypted_data)
            iv = base64.b64decode(iv)

            # AES-CBC解密
            cipher = AES.new(session_key, AES.MODE_CBC, iv)
            decrypted = cipher.decrypt(encrypted_data)

            # 去除填充
            pad = decrypted[-1]
            if pad < 1 or pad > 32:
                pad = 0
            decrypted = decrypted[:-pad]

            # 解析JSON
            result = json.loads(decrypted.decode('utf-8'))

            # 验证watermark
            if 'watermark' in result and result['watermark']['appid'] == current_app.config['WECHAT_APPID']:
                return result
            else:
                raise ValueError('数据校验失败')

        except Exception as e:
            logger.error(f"解密失败: {str(e)}")
            return None


class JWTUtils:
    @staticmethod
    def generate_token(openid, session_key):
        """生成JWT token"""
        payload = {
            'openid': openid,
            'session_key': session_key,
            'exp': datetime.utcnow() + timedelta(hours=24),
            'iat': datetime.utcnow(),
            'type': 'access'
        }
        return jwt.encode(payload, current_app.config['JWT_SECRET'], algorithm='HS256')

    @staticmethod
    def generate_refresh_token(openid):
        """生成refresh token"""
        payload = {
            'openid': openid,
            'exp': datetime.utcnow() + timedelta(days=7),
            'iat': datetime.utcnow(),
            'type': 'refresh'
        }
        return jwt.encode(payload, current_app.config['JWT_SECRET'], algorithm='HS256')

    @staticmethod
    def verify_token(token):
        """验证token"""
        try:
            payload = jwt.decode(token, current_app.config['JWT_SECRET'], algorithms=['HS256'])
            return payload
        except jwt.ExpiredSignatureError:
            logger.warning("Token已过期")
            return None
        except jwt.InvalidTokenError:
            logger.warning("无效的token")
            return None

    @staticmethod
    def get_openid_from_token(token):
        """从token中获取openid"""
        payload = JWTUtils.verify_token(token)
        if payload and payload.get('type') == 'access':
            return payload.get('openid')
        return None


# 装饰器
def token_required(f):
    """token验证装饰器"""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = None

        # 从请求头获取token
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            if auth_header.startswith('Bearer '):
                token = auth_header.split(' ')[1]

        # 从请求参数获取token
        if not token and request.is_json:
            token = request.json.get('token')

        if not token:
            return jsonify({
                'success': False,
                'message': 'Token缺失',
                'code': 401
            }), 401

        # 验证token
        payload = JWTUtils.verify_token(token)
        if not payload:
            return jsonify({
                'success': False,
                'message': '无效或过期的Token',
                'code': 401
            }), 401

        # 检查会话是否存在
        openid = payload.get('openid')
        if openid not in user_sessions:
            return jsonify({
                'success': False,
                'message': '会话不存在',
                'code': 401
            }), 401

        # 将会话信息添加到请求上下文
        request.user_session = user_sessions[openid]
        request.openid = openid

        return f(*args, **kwargs)

    return decorated_function


# API路由
@app.route('/auth/login', methods=['POST'])
def login():
    """登录接口 - 使用微信code换取openid和session_key"""

    try:
        data = request.json
        if not data or 'code' not in data:
            return jsonify({
                'success': False,
                'message': '缺少必要参数',
                'code': 400
            }), 400

        code = data['code']
        user_info = data.get('userInfo')

        # 1. 调用微信API获取openid和session_key
        wechat_url = 'https://api.weixin.qq.com/sns/jscode2session'
        params = {
            'appid': 'wx28148b9a6a58625a',
            'secret': 'c8d03c328cbb0d6fc39a1de31a0aef87',
            'js_code': code,
            'grant_type': 'authorization_code'
        }

        response = requests.get(wechat_url, params=params, timeout=10)
        result = response.json()

        if 'errcode' in result and result['errcode'] != 0:
            logger.error(f"微信登录失败: {result}")
            return jsonify({
                'success': False,
                'message': '微信登录失败',
                'error': result.get('errmsg', '未知错误'),
                'code': 400
            }), 400

        openid = result['openid']
        session_key = result.get('session_key')

        # 2. 生成JWT token
        token = JWTUtils.generate_token(openid, session_key)
        refresh_token = JWTUtils.generate_refresh_token(openid)

        # 3. 存储会话信息
        session_data = {
            'openid': openid,
            'session_key': session_key,
            'token': token,
            'refresh_token': refresh_token,
            'created_at': datetime.now().isoformat(),
            'last_active': datetime.now().isoformat()
        }

        # 4. 存储用户信息
        if user_info:
            user_info_store[openid] = {
                **user_info,
                'openid': openid,
                'updated_at': datetime.now().isoformat()
            }

        user_sessions[openid] = session_data

        # 5. 返回结果
        response_data = {
            'success': True,
            'token': token,
            'refreshToken': refresh_token,
            'openid': openid,
            'sessionKey': session_key,
            'userInfo': user_info_store.get(openid),
            'expiresIn': current_app.config['TOKEN_EXPIRY']
        }

        logger.info(f"用户登录成功: {openid}")
        return jsonify(response_data)

    except requests.exceptions.Timeout:
        logger.error("请求微信API超时")
        return jsonify({
            'success': False,
            'message': '请求超时，请稍后重试',
            'code': 504
        }), 504
    except Exception as e:
        logger.error(f"登录异常: {str(e)}")
        return jsonify({
            'success': False,
            'message': str(e),
            'code': 500
        }), 500


@app.route('/auth/userinfo', methods=['POST'])
@token_required
def save_user_info():
    """保存用户信息"""
    try:
        data = request.json
        if not data or 'userInfo' not in data:
            return jsonify({
                'success': False,
                'message': '缺少用户信息',
                'code': 400
            }), 400

        user_info = data['userInfo']
        openid = request.openid

        # 更新用户信息
        user_info_store[openid] = {
            **user_info,
            'openid': openid,
            'updated_at': datetime.now().isoformat()
        }

        logger.info(f"用户信息保存成功: {openid}")
        return jsonify({
            'success': True,
            'message': '用户信息保存成功'
        })

    except Exception as e:
        logger.error(f"保存用户信息失败: {str(e)}")
        return jsonify({
            'success': False,
            'message': '保存失败',
            'code': 500
        }), 500


@app.route('/api/auth/verify', methods=['POST'])
def verify_token():
    """验证token"""
    try:
        data = request.json
        if not data or 'token' not in data:
            return jsonify({
                'success': False,
                'message': '缺少token',
                'code': 400
            }), 400

        token = data['token']

        # 验证token
        payload = JWTUtils.verify_token(token)
        if not payload:
            return jsonify({'valid': False})

        openid = payload.get('openid')

        # 检查会话是否存在
        if openid not in user_sessions:
            return jsonify({'valid': False})

        # 检查token是否匹配
        if user_sessions[openid].get('token') != token:
            return jsonify({'valid': False})

        return jsonify({'valid': True})

    except Exception as e:
        logger.error(f"验证token失败: {str(e)}")
        return jsonify({'valid': False})


@app.route('/api/auth/refresh', methods=['POST'])
def refresh_token():
    """刷新token"""
    try:
        data = request.json
        if not data or 'refresh_token' not in data:
            return jsonify({
                'success': False,
                'message': '缺少refresh_token',
                'code': 400
            }), 400

        refresh_token = data['refresh_token']

        # 验证refresh token
        payload = JWTUtils.verify_token(refresh_token)
        if not payload or payload.get('type') != 'refresh':
            return jsonify({
                'success': False,
                'message': '无效的refresh token',
                'code': 401
            }), 401

        openid = payload.get('openid')

        # 检查会话是否存在
        if openid not in user_sessions:
            return jsonify({
                'success': False,
                'message': '会话不存在',
                'code': 401
            }), 401

        # 检查refresh token是否匹配
        if user_sessions[openid].get('refresh_token') != refresh_token:
            return jsonify({
                'success': False,
                'message': 'refresh token不匹配',
                'code': 401
            }), 401

        # 生成新的token
        session_key = user_sessions[openid].get('session_key')
        new_token = JWTUtils.generate_token(openid, session_key)
        new_refresh_token = JWTUtils.generate_refresh_token(openid)

        # 更新会话
        user_sessions[openid]['token'] = new_token
        user_sessions[openid]['refresh_token'] = new_refresh_token
        user_sessions[openid]['last_active'] = datetime.now().isoformat()

        logger.info(f"Token刷新成功: {openid}")
        return jsonify({
            'success': True,
            'token': new_token,
            'refreshToken': new_refresh_token,
            'expiresIn': current_app.config['TOKEN_EXPIRY']
        })

    except Exception as e:
        logger.error(f"刷新token失败: {str(e)}")
        return jsonify({
            'success': False,
            'message': '刷新失败',
            'code': 500
        }), 500


@app.route('/api/auth/logout', methods=['POST'])
@token_required
def logout():
    """退出登录"""
    try:
        openid = request.openid

        # 删除会话
        if openid in user_sessions:
            del user_sessions[openid]

        logger.info(f"用户退出登录: {openid}")
        return jsonify({
            'success': True,
            'message': '退出登录成功'
        })

    except Exception as e:
        logger.error(f"退出登录失败: {str(e)}")
        return jsonify({
            'success': False,
            'message': '退出失败',
            'code': 500
        }), 500


@app.route('/api/auth/phone', methods=['POST'])
@token_required
def get_phone_number():
    """获取手机号（需要解密）"""
    try:
        data = request.json
        if not data or 'encryptedData' not in data or 'iv' not in data:
            return jsonify({
                'success': False,
                'message': '缺少必要参数',
                'code': 400
            }), 400

        encrypted_data = data['encryptedData']
        iv = data['iv']
        openid = request.openid

        # 获取session_key
        if openid not in user_sessions:
            return jsonify({
                'success': False,
                'message': '会话不存在',
                'code': 401
            }), 401

        session_key = user_sessions[openid].get('session_key')
        if not session_key:
            return jsonify({
                'success': False,
                'message': 'session_key不存在',
                'code': 401
            }), 401

        # 解密手机号
        decrypted_data = WeChatUtils.decrypt_data(encrypted_data, iv, session_key)
        if not decrypted_data:
            return jsonify({
                'success': False,
                'message': '解密失败',
                'code': 400
            }), 400

        # 保存手机号到用户信息
        if openid in user_info_store:
            user_info_store[openid].update({
                'phoneNumber': decrypted_data.get('phoneNumber'),
                'purePhoneNumber': decrypted_data.get('purePhoneNumber'),
                'countryCode': decrypted_data.get('countryCode'),
                'phone_updated_at': datetime.now().isoformat()
            })

        logger.info(f"获取手机号成功: {openid}")
        return jsonify({
            'success': True,
            'phoneInfo': {
                'phoneNumber': decrypted_data.get('phoneNumber'),
                'purePhoneNumber': decrypted_data.get('purePhoneNumber'),
                'countryCode': decrypted_data.get('countryCode')
            }
        })

    except Exception as e:
        logger.error(f"获取手机号失败: {str(e)}")
        return jsonify({
            'success': False,
            'message': '获取手机号失败',
            'code': 500
        }), 500


@app.route('/api/auth/session', methods=['GET'])
@token_required
def get_session():
    """获取当前会话信息"""
    try:
        openid = request.openid

        if openid not in user_sessions:
            return jsonify({
                'success': False,
                'message': '会话不存在',
                'code': 404
            }), 404

        session_info = user_sessions[openid].copy()
        # 不返回敏感信息
        if 'session_key' in session_info:
            del session_info['session_key']

        user_info = user_info_store.get(openid, {})

        logger.info(f"获取会话信息: {openid}")
        return jsonify({
            'success': True,
            'session': session_info,
            'userInfo': user_info
        })

    except Exception as e:
        logger.error(f"获取会话信息失败: {str(e)}")
        return jsonify({
            'success': False,
            'message': '获取失败',
            'code': 500
        }), 500


# 健康检查
@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'service': 'wechat-auth-api',
        'version': '1.0.0'
    })


# 错误处理
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'success': False,
        'message': '接口不存在',
        'code': 404
    }), 404


@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({
        'success': False,
        'message': '方法不允许',
        'code': 405
    }), 405


@app.errorhandler(500)
def internal_error(error):
    logger.error(f"服务器内部错误: {str(error)}")
    return jsonify({
        'success': False,
        'message': '服务器内部错误',
        'code': 500
    }), 500


