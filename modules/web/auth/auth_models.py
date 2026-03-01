"""


认证模块数据模型


"""





from common.base_model import BaseModel








class AuthModel(BaseModel):


    """认证数据模型"""





    def __init__(self):


        super().__init__('users')





    def get_by_username(self, username):


        """根据用户名获取用户"""


        return self.db.select_one('users', where='username = %s', where_params=(username,))





    def get_by_email(self, email):


        """根据邮箱获取用户"""


        return self.db.select_one('users', where='email = %s', where_params=(email,))





    def get_by_openid(self, openid):


        """根据微信openid获取用户"""


        return self.db.select_one('users', where='wechat_openid = %s', where_params=(openid,))





    def get_by_verification_token(self, token):


        """根据验证token获取用户"""


        return self.db.select_one('users', where='verification_token = %s', where_params=(token,))





    def get_by_reset_token(self, token):


        """根据重置token获取用户"""


        return self.db.select_one('users', where='reset_token = %s AND token_expires_at > NOW()', where_params=(token,))





    def create_user(self, user_data):


        """创建用户"""


        return self.create(user_data)





    def update_verification_token(self, user_id, token):


        """更新验证token"""


        return self.update({'verification_token': token}, 'id = %s', (user_id,))





    def update_reset_token(self, user_id, token, expires_at):


        """更新重置token"""


        return self.update({


            'reset_token': token,


            'token_expires_at': expires_at


        }, 'id = %s', (user_id,))





    def verify_email(self, user_id):


        """验证邮箱"""


        return self.update({


            'email_verified': 1,


            'verification_token': None


        }, 'id = %s', (user_id,))





    def update_password(self, user_id, password_hash):


        """更新密码"""


        return self.update({


            'password_hash': password_hash,


            'reset_token': None,


            'token_expires_at': None


        }, 'id = %s', (user_id,))





    def update_wechat_openid(self, user_id, openid):


        """更新微信openid"""


        return self.update({'wechat_openid': openid}, 'id = %s', (user_id,))





    def update_last_login(self, user_id):


        """更新最后登录时间"""


        return self.update({'last_login_at': datetime.datetime.now()}, 'id = %s', (user_id,))


