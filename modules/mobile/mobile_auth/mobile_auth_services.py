"""
移动端认证模块业务逻辑服务
"""
import datetime
import random
import string
import jwt
from flask_bcrypt import Bcrypt
from config.database import BaseMySql
from config import JWT_SECRET
from modules.mobile.mobile_auth.mobile_auth_models import MobileAuthModel


class MobileAuthService:
    """移动端认证业务逻辑服务"""

    def __init__(self):
        self.mobile_auth_model = MobileAuthModel()
        self.db = BaseMySql()
        self.bcrypt = Bcrypt()

    def format_response(self, data=None, message='success', has_more=False):
        """格式化响应"""
        return {
            'code': 0,
            'message': message,
            'data': data,
            'has_more': has_more
        }

    def format_error(self, code, message):
        """格式化错误响应"""
        return {
            'code': code,
            'message': message,
            'data': None
        }

    def register(self, username, email, password):
        """用户注册"""
        existing_user = self.mobile_auth_model.get_by_username(username)
        if existing_user:
            return self.format_error(400, '用户名已存在')

        existing_email = self.mobile_auth_model.get_by_email(email)
        if existing_email:
            return self.format_error(400, '邮箱已被注册')

        hashed_password = self.bcrypt.generate_password_hash(password).decode('utf-8')

        user_data = {
            'username': username,
            'email': email,
            'password_hash': hashed_password
        }

        user_id = self.mobile_auth_model.create_user(user_data)

        return self.format_response(message='注册成功', data={'user_id': user_id})

    def login(self, username, password):
        """用户登录"""
        user = self.mobile_auth_model.get_by_username(username)

        if not user:
            return self.format_error(401, '用户名或密码错误')

        if not self.bcrypt.check_password_hash(user['password_hash'], password):
            return self.format_error(401, '用户名或密码错误')

        token = self.generate_jwt_token(user['id'])

        return self.format_response(message='登录成功', data={
            'token': token,
            'user': {
                'id': user['id'],
                'username': user['username'],
                'email': user['email'],
                'avatar': user.get('avatar', '')
            }
        })

    def forgot_password(self, email):
        """忘记密码"""
        user = self.mobile_auth_model.get_by_email(email)

        if not user:
            return self.format_error(404, '该邮箱未注册')

        reset_token = self.generate_reset_token()
        expiry = datetime.datetime.now() + datetime.timedelta(hours=1)

        self.mobile_auth_model.save_reset_token(user['id'], reset_token, expiry)

        return self.format_response(message='重置密码邮件已发送')

    def reset_password(self, token, new_password):
        """重置密码"""
        reset_record = self.mobile_auth_model.get_reset_token(token)

        if not reset_record:
            return self.format_error(400, '重置链接已失效')

        if datetime.datetime.now() > reset_record['expiry']:
            return self.format_error(400, '重置链接已过期')

        hashed_password = self.bcrypt.generate_password_hash(new_password).decode('utf-8')

        self.mobile_auth_model.update_password(reset_record['user_id'], hashed_password)
        self.mobile_auth_model.delete_reset_token(token)

        return self.format_response(message='密码重置成功')

    def change_password(self, user_id, old_password, new_password):
        """修改密码"""
        user = self.mobile_auth_model.get_by_id(user_id)

        if not user:
            return self.format_error(404, '用户不存在')

        if not self.bcrypt.check_password_hash(user['password_hash'], old_password):
            return self.format_error(400, '旧密码错误')

        hashed_password = self.bcrypt.generate_password_hash(new_password).decode('utf-8')

        self.mobile_auth_model.update_password(user_id, hashed_password)

        return self.format_response(message='密码修改成功')

    def wechat_login(self, code):
        """微信登录"""
        access_token_url = f'https://api.weixin.qq.com/sns/oauth2/access_token?appid={WECHAT_APPID}&secret={WECHAT_APPSECRET}&code={code}&grant_type=authorization_code'

        response = requests.get(access_token_url)
        data = response.json()

        if 'errcode' in data:
            return self.format_error(400, '微信授权失败')

        openid = data.get('openid')
        access_token = data.get('access_token')

        user_info_url = f'https://api.weixin.qq.com/sns/userinfo?access_token={access_token}&openid={openid}'

        response = requests.get(user_info_url)
        user_info = response.json()

        if 'errcode' in user_info:
            return self.format_error(400, '获取用户信息失败')

        user = self.mobile_auth_model.get_by_openid(openid)

        if user:
            token = self.generate_jwt_token(user['id'])
            return self.format_response(message='登录成功', data={
                'token': token,
                'user': {
                    'id': user['id'],
                    'username': user['username'],
                    'avatar': user.get('avatar', '')
                }
            })
        else:
            username = user_info.get('nickname', f'wx_{openid[:8]}')
            avatar = user_info.get('headimgurl', '')

            user_data = {
                'username': username,
                'wechat_openid': openid,
                'avatar': avatar
            }

            user_id = self.mobile_auth_model.create_user(user_data)
            token = self.generate_jwt_token(user_id)

            return self.format_response(message='登录成功', data={
                'token': token,
                'user': {
                    'id': user_id,
                    'username': username,
                    'avatar': avatar
                }
            })

    def refresh_token(self, user_id):
        """刷新Token"""
        user = self.mobile_auth_model.get_by_id(user_id)

        if not user:
            return self.format_error(404, '用户不存在')

        token = self.generate_jwt_token(user_id)

        return self.format_response(message='刷新成功', data={'token': token})

    def verify_email(self, token):
        """验证邮箱"""
        verification_record = self.mobile_auth_model.get_verification_token(token)

        if not verification_record:
            return self.format_error(400, '验证链接已失效')

        if datetime.datetime.now() > verification_record['expiry']:
            return self.format_error(400, '验证链接已过期')

        self.mobile_auth_model.update_email_verified(verification_record['user_id'])
        self.mobile_auth_model.delete_verification_token(token)

        return self.format_response(message='邮箱验证成功')

    def send_verification_email(self, user_id):
        """发送验证邮件"""
        user = self.mobile_auth_model.get_by_id(user_id)

        if not user:
            return self.format_error(404, '用户不存在')

        if user.get('email_verified'):
            return self.format_error(400, '邮箱已验证')

        verification_token = self.generate_verification_token()
        expiry = datetime.datetime.now() + datetime.timedelta(hours=24)

        self.mobile_auth_model.save_verification_token(user_id, verification_token, expiry)

        return self.format_response(message='验证邮件已发送')

    def get_user(self, user_id):
        """获取用户信息"""
        user = self.mobile_auth_model.get_by_id(user_id)
        return user

    def generate_jwt_token(self, user_id):
        """生成JWT Token"""
        payload = {
            'user_id': user_id,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(days=7)
        }
        return jwt.encode(payload, JWT_SECRET, algorithm='HS256')

    def generate_reset_token(self):
        """生成重置密码Token"""
        return ''.join(random.choices(string.ascii_letters + string.digits, k=32))

    def generate_verification_token(self):
        """生成验证邮箱Token"""
        return ''.join(random.choices(string.ascii_letters + string.digits, k=32))
