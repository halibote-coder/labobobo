"""


管理员认证模块数据模型


"""





from config.database import BaseMySql








class AdminAuthModel:


    """管理员认证数据模型"""


    


    def __init__(self):


        self.db = BaseMySql()


    


    def get_admin_by_username(self, username):


        """根据用户名获取管理员"""


        return self.db.select_one('admins', where='username = %s', where_params=(username,))


    


    def get_admin_by_id(self, admin_id):


        """根据ID获取管理员"""


        return self.db.select_one('admins', where='id = %s', where_params=(admin_id,))


