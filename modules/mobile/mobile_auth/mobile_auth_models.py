"""


移动端认证模块数据模型


"""





from config.database import BaseMySql








class MobileAuthModel:


    """移动端认证数据模型"""


    


    def __init__(self):


        self.db = BaseMySql()


    


    def get_by_username(self, username):


        """根据用户名获取用户"""


        return self.db.select_one('users', where='username = %s', where_params=(username,))


    


    def get_by_email(self, email):


        """根据邮箱获取用户"""


        return self.db.select_one('users', where='email = %s', where_params=(email,))


    


    def get_by_openid(self, openid):


        """根据微信openid获取用户"""


        return self.db.select_one('users', where='wechat_openid = %s', where_params=(openid,))


    


    def create_user(self, user_data):


        """创建用户"""


        return self.db.insert('users', user_data)


    


    def get_by_id(self, user_id):


        """根据ID获取用户"""


        return self.db.select_one('users', where='id = %s', where_params=(user_id,))


