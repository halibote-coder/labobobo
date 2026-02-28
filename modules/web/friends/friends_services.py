"""


PC端好友模块业务逻辑服务


"""





import datetime


from config.database import BaseMySql


from modules.web.friends.friends_models import FriendsModel


from modules.web.user.user_models import UserModel








class FriendsService:


    """好友业务逻辑服务"""


    


    def __init__(self):


        self.friends_model = FriendsModel()


        self.user_model = UserModel()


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


    


    def get_friend_list(self, user_id, page=1, page_size=20):


        """获取好友列表"""


        friends = self.friends_model.get_friend_list(user_id, page, page_size)


        return self.format_response(data=friends, has_more=len(friends) == page_size)


    


    def send_friend_request(self, user_id, friend_id, message):


        """发送好友请求"""


        if user_id == friend_id:


            return self.format_error(400, '不能添加自己为好友')


        


        friend = self.user_model.get_by_id(friend_id)


        if not friend:


            return self.format_error(404, '用户不存在')


        


        existing_friend = self.friends_model.get_friend_status(user_id, friend_id)


        if existing_friend:


            if existing_friend['status'] == 'accepted':


                return self.format_error(400, '你们已经是好友了')


            elif existing_friend['status'] == 'pending':


                return self.format_error(400, '好友请求已发送，等待对方验证')


        


        request_id = self.friends_model.create_friend_request(user_id, friend_id, message)


        return self.format_response(message='好友请求已发送', data={'request_id': request_id})


    


    def get_friend_requests(self, user_id, page=1, page_size=20):


        """获取收到的好友请求列表"""


        requests = self.friends_model.get_friend_requests(user_id, page, page_size)


        return self.format_response(data=requests, has_more=len(requests) == page_size)


    


    def handle_friend_request(self, user_id, request_id, action):


        """处理好友请求（接受/拒绝）"""


        if action not in ['accept', 'reject']:


            return self.format_error(400, '操作类型无效')


        


        friend_request = self.friends_model.get_friend_request(request_id, user_id)


        if not friend_request:


            return self.format_error(404, '好友请求不存在')


        


        status = 'accepted' if action == 'accept' else 'rejected'


        self.friends_model.update_friend_request(request_id, status)


        


        message = '好友请求已接受' if action == 'accept' else '好友请求已拒绝'


        return self.format_response(message=message, data={'request_id': request_id, 'status': action})


    


    def check_friend_status(self, user_id, friend_id):


        """检查好友状态"""


        if user_id == friend_id:


            return self.format_response(data={'status': 'self', 'is_friend': True})


        


        friend_status = self.friends_model.get_friend_status(user_id, friend_id)


        if friend_status:


            status = friend_status['status']


            is_friend = status == 'accepted'


        else:


            status = 'none'


            is_friend = False


        


        return self.format_response(data={'status': status, 'is_friend': is_friend})


    


    def delete_friend(self, user_id, friend_id):


        """删除好友"""


        if user_id == friend_id:


            return self.format_error(400, '不能删除自己')


        


        friend = self.friends_model.get_friend_relationship(user_id, friend_id)


        if not friend:


            return self.format_error(404, '好友关系不存在')


        


        self.friends_model.delete_friend(user_id, friend_id)


        return self.format_response(message='好友删除成功')


    


    def get_recommendations(self, user_id, page=1, page_size=20):


        """获取推荐好友列表"""


        recommendations = self.friends_model.get_recommendations(user_id, page, page_size)


        return self.format_response(data=recommendations, has_more=len(recommendations) == page_size)


    


    def get_friend_groups(self, user_id):


        """获取好友分组"""


        groups = self.friends_model.get_friend_groups(user_id)


        return self.format_response(data=groups)


    


    def create_friend_group(self, user_id, name, description):


        """创建好友分组"""


        if not name:


            return self.format_error(400, '分组名称不能为空')


        


        existing_group = self.db.query_one(


            'SELECT * FROM friend_groups WHERE user_id = %s AND name = %s',


            (user_id, name)


        )


        if existing_group:


            return self.format_error(400, '分组名称已存在')


        


        group_id = self.friends_model.create_friend_group(user_id, name, description)


        return self.format_response(message='分组创建成功', data={'group_id': group_id, 'name': name, 'description': description, 'friend_count': 0})


    


    def update_friend_group(self, user_id, group_id, name, description):


        """更新好友分组"""


        group = self.friends_model.get_friend_group(group_id, user_id)


        if not group:


            return self.format_error(404, '分组不存在')


        


        if name:


            existing_group = self.db.query_one(


                'SELECT * FROM friend_groups WHERE user_id = %s AND name = %s AND id != %s',


                (user_id, name, group_id)


            )


            if existing_group:


                return self.format_error(400, '分组名称已存在')


        


        update_data = {'updated_at': datetime.datetime.now()}


        if name:


            update_data['name'] = name


        if description is not None:


            update_data['description'] = description


        


        self.friends_model.update_friend_group(group_id, user_id, update_data)


        return self.format_response(message='分组更新成功', data={'group_id': group_id, **update_data})


    


    def delete_friend_group(self, user_id, group_id):


        """删除好友分组"""


        group = self.friends_model.get_friend_group(group_id, user_id)


        if not group:


            return self.format_error(404, '分组不存在')


        


        self.friends_model.delete_user_friend_groups(group_id)


        self.friends_model.delete_friend_group(group_id, user_id)


        return self.format_response(message='分组删除成功')


    


    def add_friend_to_group(self, user_id, group_id, friend_id):


        """将好友添加到分组"""


        group = self.friends_model.get_friend_group(group_id, user_id)


        if not group:


            return self.format_error(404, '分组不存在')


        


        friend = self.friends_model.get_friend_relationship(user_id, friend_id)


        if not friend:


            return self.format_error(400, '只能将好友添加到分组')


        


        existing = self.friends_model.get_user_friend_group(group_id, friend_id)


        if existing:


            return self.format_error(400, '好友已在分组中')


        


        self.friends_model.add_friend_to_group(group_id, friend_id)


        return self.format_response(message='好友已添加到分组')


    


    def remove_friend_from_group(self, user_id, group_id, friend_id):


        """从分组中移除好友"""


        group = self.friends_model.get_friend_group(group_id, user_id)


        if not group:


            return self.format_error(404, '分组不存在')


        


        self.friends_model.remove_friend_from_group(group_id, friend_id)


        return self.format_response(message='好友已从分组中移除')


    


    def get_group_friends(self, user_id, group_id):


        """获取分组中的好友"""


        group = self.friends_model.get_friend_group(group_id, user_id)


        if not group:


            return self.format_error(404, '分组不存在')


        


        friends = self.friends_model.get_group_friends(group_id, user_id)


        return self.format_response(data=friends)


