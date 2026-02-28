"""


移动端认证模块业务逻辑服务


"""





import datetime


import random


import string


import jwt


from flask_bcrypt import Bcrypt


from config.database import BaseMySql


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


    


    def generate_token(self, length=32):


        """生成随机token"""


        return ''.join(random.choices(string.ascii_letters + string.digits, k=length))


    


    def login(self, username, password):


        """用户登录"""


        user = self.mobile_auth_model.get_by_username(username)


        


        if not user or not self.bcrypt.check_password_hash(user['password_hash'], password):


            return self.format_error(401, 'Invalid credentials!')


        


        token = self.generate_jwt_token(user['id'])


        


        return self.format_response(data={


            'token': token,


            'user': {


                'id': user['id'],


                'username': user['username'],


                'email': user['email']


            }


        })


    


    def generate_jwt_token(self, user_id):


        """生成JWT token"""


        import os


        jwt_secret_key = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key'


        return jwt.encode({


            'user_id': user_id,


            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)


        }, jwt_secret_key)


    


    def register(self, username, email, password):


        """用户注册"""


        if self.mobile_auth_model.get_by_username(username):


            return self.format_error(400, 'Username already exists!')


        


        if self.mobile_auth_model.get_by_email(email):


            return self.format_error(400, 'Email already exists!')


        


        hashed_password = self.bcrypt.generate_password_hash(password).decode('utf-8')


        verification_token = self.generate_token()


        


        user_data = {


            'username': username,


            'email': email,


            'password_hash': hashed_password,


            'email_verified': False,


            'verification_token': verification_token,


            'token_expires_at': datetime.datetime.utcnow() + datetime.timedelta(hours=24)


        }


        


        user_id = self.mobile_auth_model.create_user(user_data)


        


        return self.format_response(data={'user_id': user_id}, message='User created successfully!')


    


    def wechat_login(self, code):


        """微信登录"""


        from config import WECHAT_APPID, WECHAT_APPSECRET


        import requests


        


        token_url = f"https://api.weixin.qq.com/sns/oauth2/access_token?appid={WECHAT_APPID}&secret={WECHAT_APPSECRET}&code={code}&grant_type=authorization_code"


        


        response = requests.get(token_url, timeout=10)


        data = response.json()


        


        if 'errcode' in data:


            return self.format_error(400, f'获取access_token失败: {data.get("errmsg")}')


        


        access_token = data.get('access_token')


        openid = data.get('openid')


        


        userinfo_url = f"https://api.weixin.qq.com/sns/userinfo?access_token={access_token}&openid={openid}&lang=zh_CN"


        userinfo_response = requests.get(userinfo_url, timeout=10)


        userinfo = userinfo_response.json()


        


        if 'errcode' in userinfo:


            return self.format_error(400, f'获取用户信息失败: {userinfo.get("errmsg")}')


        


        existing_user = self.mobile_auth_model.get_by_openid(openid)


        


        if existing_user:


            user_id = existing_user['id']


        else:


            username = f"wechat_{openid[:8]}"


            nickname = userinfo.get('nickname', username)


            email = f"wechat_{openid}@example.com"


            


            password = ''.join(random.choices(string.ascii_letters + string.digits, k=12))


            hashed_password = self.bcrypt.generate_password_hash(password).decode('utf-8')


            


            user_data = {


                'username': username,


                'email': email,


                'password_hash': hashed_password,


                'wechat_openid': openid,


                'wechat_nickname': nickname


            }


            


            user_id = self.mobile_auth_model.create_user(user_data)


        


        token = self.generate_jwt_token(user_id)


        user = self.mobile_auth_model.get_by_id(user_id)


        


        return self.format_response(data={


            'token': token,


            'user': {


                'id': user['id'],


                'username': user['username'],


                'email': user['email']


            }


        })


    


    def verify_token(self, token):


        """验证token"""


        import os


        jwt_secret_key = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key'


        


        try:


            data = jwt.decode(token, jwt_secret_key, algorithms=["HS256"])


            user = self.mobile_auth_model.get_by_id(data['user_id'])


            return user


        except:


            return None


