"""


管理员管理模块数据模型


"""





from config.database import BaseMySql








class AdminModel:


    """管理员数据模型"""


    


    def __init__(self):


        self.db = BaseMySql()


    


    def get_admins(self, search=None, status=None, page=1, page_size=10):


        """获取管理员列表"""


        offset = (page - 1) * page_size


        


        where_conditions = []


        where_params = []


        


        if search:


            where_conditions.append('(username LIKE %s OR email LIKE %s)')


            where_params.extend([f'%{search}%', f'%{search}%'])


        


        if status:


            where_conditions.append('status = %s')


            where_params.append(status)


        


        where_clause = ' AND '.join(where_conditions) if where_conditions else '1=1'


        


        total = self.db.count('system_users', where=where_clause, where_params=tuple(where_params) if where_params else None)


        


        where_params.extend([page_size, offset])


        admins = self.db.select('system_users', where=where_clause, where_params=tuple(where_params), order_by='created_at DESC', limit=page_size, offset=offset)


        


        return admins, total


    


    def get_admin(self, admin_id):


        """获取单个管理员"""


        return self.db.select_one('system_users', where='id = %s', where_params=(admin_id,))


    


    def get_admin_by_username(self, username):


        """根据用户名获取管理员"""


        return self.db.select_one('system_users', where='username = %s', where_params=(username,))


    


    def create_admin(self, admin_data):


        """创建管理员"""


        return self.db.insert('system_users', admin_data)


    


    def update_admin(self, admin_id, update_data):


        """更新管理员"""


        return self.db.update('system_users', update_data, where='id = %s', where_params=(admin_id,))


    


    def delete_admin(self, admin_id):


        """删除管理员"""


        return self.db.delete_one('system_users', where='id = %s', where_params=(admin_id,))


