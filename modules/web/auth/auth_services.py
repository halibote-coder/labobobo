"""
认证模块服务层
"""

import datetime
import jwt
import secrets
from flask_bcrypt import Bcrypt
from common.base_service import BaseService
from modules.web.auth.auth_models import AuthModel


class AuthService(BaseService):
    """认证业务逻辑服务"""

    def __init__(self):
        self.auth_model = AuthModel()
        self.bcrypt = Bcrypt()





    def register(self, user_data):


        """用户注册"""


        username = user_data.get('username', '').strip()


        email = user_data.get('email', '').strip()


        password = user_data.get('password', '').strip()





        if not username or not email or not password:


            return self.format_error(400, 'Missing required fields')





        if len(password) < 6:


            return self.format_error(400, 'Password must be at least 6 characters')





        if self.auth_model.get_by_username(username):


            return self.format_error(400, 'Username already exists')





        if self.auth_model.get_by_email(email):


            return self.format_error(400, 'Email already exists')





        hashed_password = self.bcrypt.generate_password_hash(password).decode('utf-8')


        verification_token = secrets.token_urlsafe(32)





        user_data = {


            'username': username,


            'email': email,


            'password_hash': hashed_password,


            'verification_token': verification_token,


            'is_verified': False,


            'created_at': datetime.datetime.now(),


            'updated_at': datetime.datetime.now()


        }





        user_id = self.auth_model.create_user(user_data)


        user_data['id'] = user_id





        return self.format_response(data={


            'user': user_data,


            'verification_token': verification_token


        })





    def login(self, username, password):


        """用户登录"""


        user = self.auth_model.get_by_username(username)


        if not user:


            return self.format_error(401, 'Invalid credentials')





        if not self.bcrypt.check_password_hash(user['password_hash'], password):


            return self.format_error(401, 'Invalid credentials')





        if not user.get('is_verified', False):


            return self.format_error(401, 'Email not verified')





         # self.auth_model.update_last_login(user['id'])





        token = self.generate_token(user['id'])


        refresh_token = self.generate_refresh_token(user['id'])





        return self.format_response(data={


            'token': token,


            'refresh_token': refresh_token,


            'user': {


                'id': user['id'],


                'username': user['username'],


                'email': user['email'],


                'avatar': user.get('avatar', '')


            }


        })





    def wechat_login(self, openid, nickname):


        """微信登录"""


        user = self.auth_model.get_by_openid(openid)





        if user:


           # self.auth_model.update_last_login(user['id'])


            token = self.generate_token(user['id'])


            refresh_token = self.generate_refresh_token(user['id'])





            return self.format_response(data={


                'token': token,


                'refresh_token': refresh_token,


                'user': {


                    'id': user['id'],


                    'username': user['username'],


                    'email': user.get('email', ''),


                    'avatar': user.get('avatar', '')


                }


            })


        else:


            username = f"wx_{openid[:8]}"


            email = f"{username}@wechat.temp"





            hashed_password = self.bcrypt.generate_password_hash(secrets.token_urlsafe(16)).decode('utf-8')





            user_data = {


                'username': username,


                'email': email,


                'password_hash': hashed_password,


                'wechat_openid': openid,


                'is_verified': True,


                'created_at': datetime.datetime.now(),


                'updated_at': datetime.datetime.now()


            }





            user_id = self.auth_model.create_user(user_data)


            user_data['id'] = user_id





            token = self.generate_token(user_id)


            refresh_token = self.generate_refresh_token(user_id)





            return self.format_response(data={


                'token': token,


                'refresh_token': refresh_token,


                'user': {


                    'id': user_id,


                    'username': username,


                    'email': email,


                    'avatar': ''


                }


            })





    def verify_email(self, token):


        """验证邮箱"""


        user = self.auth_model.get_by_verification_token(token)


        if not user:


            return self.format_error(400, 'Invalid or expired token')





        self.auth_model.verify_email(user['id'])


        return self.format_response(message='Email verified successfully')





    def request_password_reset(self, email):


        """请求密码重置"""


        user = self.auth_model.get_by_email(email)


        if not user:


            return self.format_error(404, 'User not found')





        reset_token = secrets.token_urlsafe(32)


        expires_at = datetime.datetime.now() + datetime.timedelta(hours=1)





        self.auth_model.update_reset_token(user['id'], reset_token, expires_at)





        return self.format_response(data={'reset_token': reset_token})





    def reset_password(self, token, new_password):


        """重置密码"""


        user = self.auth_model.get_by_reset_token(token)


        if not user:


            return self.format_error(400, 'Invalid or expired token')





        if len(new_password) < 6:


            return self.format_error(400, 'Password must be at least 6 characters')





        hashed_password = self.bcrypt.generate_password_hash(new_password).decode('utf-8')


        self.auth_model.update_password(user['id'], hashed_password)





        return self.format_response(message='Password reset successfully')





    def refresh_token(self, refresh_token):


        """刷新Token"""


        try:


            from config import JWT_SECRET


            payload = jwt.decode(refresh_token, JWT_SECRET, algorithms=["HS256"])


            user_id = payload['user_id']


            token_type = payload.get('type', 'access')





            if token_type != 'refresh':


                return self.format_error(401, 'Invalid token type')





            user = self.auth_model.get_by_id(user_id)


            if not user:


                return self.format_error(401, 'User not found')





            new_token = self.generate_token(user_id)


            new_refresh_token = self.generate_refresh_token(user_id)





            return self.format_response(data={


                'token': new_token,


                'refresh_token': new_refresh_token


            })


        except jwt.ExpiredSignatureError:


            return self.format_error(401, 'Token expired')


        except jwt.InvalidTokenError:


            return self.format_error(401, 'Invalid token')





    def verify_token(self, token):


        """验证Token"""


        try:


            from config import JWT_SECRET


            payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])


            user_id = payload['user_id']





            user = self.auth_model.get_by_id(user_id)


            if not user:


                return None





            return {


                'id': user['id'],


                'username': user['username'],


                'email': user['email'],


                'avatar': user.get('avatar', '')


            }


        except jwt.ExpiredSignatureError:


            return None


        except jwt.InvalidTokenError:


            return None





    def generate_token(self, user_id):


        """生成访问Token"""


        from config import JWT_SECRET, TOKEN_EXPIRY


        payload = {


            'user_id': user_id,


            'type': 'access',


            'exp': datetime.datetime.utcnow() + datetime.timedelta(seconds=TOKEN_EXPIRY)


        }


        return jwt.encode(payload, JWT_SECRET, algorithm="HS256")





    def generate_refresh_token(self, user_id):


        """生成刷新Token"""


        from config import JWT_SECRET, REFRESH_TOKEN_EXPIRY


        payload = {


            'user_id': user_id,


            'type': 'refresh',


            'exp': datetime.datetime.utcnow() + datetime.timedelta(seconds=REFRESH_TOKEN_EXPIRY)


        }


        return jwt.encode(payload, JWT_SECRET, algorithm="HS256")


