"""
移动端认证模块路由
"""
import datetime
import os
import random
import string
from functools import wraps
import requests
import json
import jwt
from flask import Blueprint, request, jsonify, render_template
from flask_bcrypt import Bcrypt
from config.database import BaseMySql
from config import WECHAT_APPID, WECHAT_APPSECRET, WECHAT_REDIRECT_URI, WECHAT_REDIRECT_URI_MOBILE, JWT_SECRET
from common.email.sender import email_sender
from modules.mobile.mobile_auth.mobile_auth_services import MobileAuthService

bp = Blueprint('mobile_auth', __name__, url_prefix='/mobile/auth', template_folder='templates')
bcrypt = Bcrypt()
db = BaseMySql()
mobile_auth_service = MobileAuthService()


def generate_token(length=32):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))


def get_token_expiry():
    return datetime.datetime.utcnow() + datetime.timedelta(hours=24)


def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None

        # 首先尝试从Authorization头获取token
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            if auth_header.startswith('Bearer '):
                token = auth_header.split(' ')[1]
        
        # 如果头中没有token，尝试从URL参数获取
        if not token:
            token = request.args.get('token')

        if not token:
            return jsonify({'code': 401, 'message': 'Token is missing'}), 401

        try:
            data = jwt.decode(token, JWT_SECRET, algorithms=['HS256'])
            current_user = mobile_auth_service.get_user(data['user_id'])
            if not current_user:
                return jsonify({'code': 401, 'message': 'Invalid token'}), 401
        except jwt.ExpiredSignatureError:
            return jsonify({'code': 401, 'message': 'Token expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'code': 401, 'message': 'Token is invalid'}), 401
        except Exception as e:
            return jsonify({'code': 401, 'message': f'Token validation failed: {str(e)}'}), 401

        return f(current_user, *args, **kwargs)

    return decorated


@bp.route('/signup', methods=['GET'])
def signup():
    """注册页面"""
    return render_template('mobile_auth.html')


@bp.route('/register', methods=['POST'])
def register():
    """用户注册"""
    try:
        data = request.get_json()

        username = data.get('username')
        email = data.get('email')
        password = data.get('password')

        if not all([username, email, password]):
            return jsonify({'code': 400, 'message': '用户名、邮箱和密码不能为空'}), 400

        result = mobile_auth_service.register(username, email, password)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'注册失败: {str(e)}'}), 500


@bp.route('/login', methods=['POST'])
def login():
    """用户登录"""
    try:
        data = request.get_json()

        username = data.get('username')
        password = data.get('password')

        if not all([username, password]):
            return jsonify({'code': 400, 'message': '用户名和密码不能为空'}), 400

        result = mobile_auth_service.login(username, password)
        
        if result['code'] == 0 and result['data'].get('token'):
            response = jsonify(result)
            response.set_cookie('token', result['data']['token'], httponly=False, max_age=86400)
            return response
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'登录失败: {str(e)}'}), 500


@bp.route('/logout', methods=['POST'])
@token_required
def logout(current_user):
    """用户登出"""
    try:
        return jsonify({'code': 0, 'message': '登出成功'})
    except Exception as e:
        return jsonify({'code': 500, 'message': f'登出失败: {str(e)}'}), 500


@bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    """忘记密码"""
    try:
        data = request.get_json()

        email = data.get('email')

        if not email:
            return jsonify({'code': 400, 'message': '邮箱不能为空'}), 400

        result = mobile_auth_service.forgot_password(email)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'发送重置邮件失败: {str(e)}'}), 500


@bp.route('/reset-password', methods=['POST'])
def reset_password():
    """重置密码"""
    try:
        data = request.get_json()

        token = data.get('token')
        new_password = data.get('new_password')

        if not all([token, new_password]):
            return jsonify({'code': 400, 'message': 'Token和新密码不能为空'}), 400

        result = mobile_auth_service.reset_password(token, new_password)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'重置密码失败: {str(e)}'}), 500


@bp.route('/change-password', methods=['POST'])
@token_required
def change_password(current_user):
    """修改密码"""
    try:
        user_id = current_user['id']
        data = request.get_json()

        old_password = data.get('old_password')
        new_password = data.get('new_password')

        if not all([old_password, new_password]):
            return jsonify({'code': 400, 'message': '旧密码和新密码不能为空'}), 400

        result = mobile_auth_service.change_password(user_id, old_password, new_password)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'修改密码失败: {str(e)}'}), 500


@bp.route('/wechat/login', methods=['GET'])
def wechat_login():
    """微信登录"""
    try:
        code = request.args.get('code')

        if not code:
            return jsonify({'code': 400, 'message': '授权码不能为空'}), 400

        result = mobile_auth_service.wechat_login(code)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'微信登录失败: {str(e)}'}), 500


@bp.route('/wechat/qrcode', methods=['GET'])
def wechat_qrcode():
    """获取微信登录二维码URL"""
    try:
        if not WECHAT_APPID:
            return jsonify({'code': 500, 'message': '微信APPID未配置'}), 500

        import urllib.parse
        encoded_redirect_uri = urllib.parse.quote(WECHAT_REDIRECT_URI_MOBILE, safe='')
        auth_url = f"https://open.weixin.qq.com/connect/qrconnect?appid={WECHAT_APPID}&redirect_uri={encoded_redirect_uri}&response_type=code&scope=snsapi_login&state=STATE#wechat_redirect"

        return jsonify({'code': 0, 'message': 'success', 'data': {'auth_url': auth_url}})
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取二维码失败: {str(e)}'}), 500


@bp.route('/wechat/callback', methods=['GET'])
def wechat_callback():
    """微信回调处理"""
    try:
        code = request.args.get('code')

        if not code:
            return jsonify({'code': 400, 'message': '获取code失败'}), 400

        result = mobile_auth_service.wechat_login(code)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'微信登录失败: {str(e)}'}), 500


@bp.route('/wechat/qrcode/page', methods=['GET'])
def wechat_qrcode_page():
    """显示微信登录二维码页面"""
    return render_template('mobile_wechat_qrcode.html')


@bp.route('/refresh', methods=['POST'])
@token_required
def refresh_token(current_user):
    """刷新Token"""
    try:
        user_id = current_user['id']
        result = mobile_auth_service.refresh_token(user_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'刷新Token失败: {str(e)}'}), 500


@bp.route('/verify-email', methods=['POST'])
def verify_email():
    """验证邮箱"""
    try:
        data = request.get_json()

        token = data.get('token')

        if not token:
            return jsonify({'code': 400, 'message': 'Token不能为空'}), 400

        result = mobile_auth_service.verify_email(token)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'验证邮箱失败: {str(e)}'}), 500


@bp.route('/send-verification', methods=['POST'])
@token_required
def send_verification_email(current_user):
    """发送验证邮件"""
    try:
        user_id = current_user['id']
        result = mobile_auth_service.send_verification_email(user_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'发送验证邮件失败: {str(e)}'}), 500


@bp.route('/privacy_policy', methods=['GET'])
def privacy_policy():
    """隐私政策页面"""
    return render_template('mobile_privacy_policy.html')


@bp.route('/user_agreement', methods=['GET'])
def user_agreement():
    """用户服务协议页面"""
    return render_template('mobile_user_agreement.html')
