"""


管理员认证模块业务逻辑服务


"""





import jwt


import datetime


from config.database import BaseMySql


from modules.admin.admin_auth.admin_auth_models import AdminAuthModel








class AdminAuthService:


    """管理员认证业务逻辑服务"""


    


    def __init__(self):


        self.admin_auth_model = AdminAuthModel()


        self.db = BaseMySql()


    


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


    


    def login(self, username, password):


        """管理员登录"""


        admin = self.admin_auth_model.get_admin_by_username(username)


        


        if not admin:


            return self.format_error(401, '用户名或密码错误')


        


        from flask_bcrypt import Bcrypt


        bcrypt = Bcrypt()


        


        if not bcrypt.check_password_hash(admin['password_hash'], password):


            return self.format_error(401, '用户名或密码错误')


        


        token = self.generate_token(admin['id'])


        


        return self.format_response(data={


            'token': token,


            'admin': {


                'id': admin['id'],


                'username': admin['username'],


                'email': admin.get('email', ''),


                'role': admin.get('role', 'admin')


            }


        })


    


    def generate_token(self, admin_id):


        """生成JWT token"""


        import os


        jwt_secret_key = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key'


        return jwt.encode({


            'admin_id': admin_id,


            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)


        }, jwt_secret_key)


    


    def check_login(self, token):


        """检查登录状态"""


        import os


        jwt_secret_key = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key'


        


        try:


            data = jwt.decode(token, jwt_secret_key, algorithms=["HS256"])


            admin = self.admin_auth_model.get_admin_by_id(data['admin_id'])


            


            if not admin:


                return self.format_error(401, '管理员不存在')


            


            return self.format_response(data={


                'admin': {


                    'id': admin['id'],


                    'username': admin['username'],


                    'email': admin.get('email', ''),


                    'role': admin.get('role', 'admin')


                }


            })


        except:


            return self.format_error(401, 'Token无效')


