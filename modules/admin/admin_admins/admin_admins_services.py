"""


管理员管理模块业务逻辑服务


"""





import datetime


import bcrypt


from config.database import BaseMySql


from modules.admin.admin_admins.admin_admins_models import AdminModel








class AdminService:


    """管理员业务逻辑服务"""


    


    def __init__(self):


        self.admin_model = AdminModel()


        self.db = BaseMySql()


    


    def format_response(self, data=None, message='success', has_more=False):


        """格式化响应"""


        response = {


            'code': 0,


            'message': message


        }


        if data is not None:


            response['data'] = data


        if has_more:


            response['has_more'] = has_more


        return response


    


    def format_error(self, code, message):


        """格式化错误响应"""


        return {


            'code': code,


            'message': message,


            'data': None


        }


    


    def get_admins(self, search=None, status=None, page=1, page_size=10):


        """获取管理员列表"""


        admins, total = self.admin_model.get_admins(search, status, page, page_size)


        has_more = page * page_size < total


        


        return self.format_response(data={


            'admins': admins,


            'total': total,


            'page': page,


            'pageSize': page_size,


            'has_more': has_more


        })


    


    def get_admin(self, admin_id):


        """获取单个管理员详情"""


        admin = self.admin_model.get_admin(admin_id)


        


        if not admin:


            return self.format_error(404, '管理员不存在')


        


        return self.format_response(data={'admin': admin})


    


    def create_admin(self, username, password, role='admin', status='active'):


        """创建管理员"""


        if not username:


            return self.format_error(400, '用户名不能为空')


        


        if not password:


            return self.format_error(400, '密码不能为空')


        


        existing_admin = self.admin_model.get_admin_by_username(username)


        if existing_admin:


            return self.format_error(400, '用户名已存在')


        


        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


        


        admin_data = {


            'username': username,


            'password': hashed_password,


            'role': role,


            'status': status,


            'created_at': datetime.datetime.now()


        }


        


        admin_id = self.admin_model.create_admin(admin_data)


        return self.format_response(data={'admin_id': admin_id}, message='创建管理员成功')


    


    def update_admin(self, admin_id, username=None, password=None, role=None, status=None):


        """更新管理员"""


        admin = self.admin_model.get_admin(admin_id)


        


        if not admin:


            return self.format_error(404, '管理员不存在')


        


        if admin['username'] == 'admin':


            return self.format_error(400, '不能修改默认管理员')


        


        update_data = {}


        


        if username:


            existing_admin = self.admin_model.get_admin_by_username(username)


            if existing_admin and existing_admin['id'] != admin_id:


                return self.format_error(400, '用户名已存在')


            update_data['username'] = username


        


        if password:


            hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


            update_data['password'] = hashed_password


        


        if role:


            update_data['role'] = role


        


        if status:


            update_data['status'] = status


        


        if update_data:


            update_data['updated_at'] = datetime.datetime.now()


            self.admin_model.update_admin(admin_id, update_data)


        


        return self.format_response(message='更新管理员成功')


    


    def delete_admin(self, admin_id):


        """删除管理员"""


        admin = self.admin_model.get_admin(admin_id)


        


        if not admin:


            return self.format_error(404, '管理员不存在')


        


        if admin['username'] == 'admin':


            return self.format_error(400, '不能删除默认管理员')


        


        self.admin_model.delete_admin(admin_id)


        return self.format_response(message='删除管理员成功')


