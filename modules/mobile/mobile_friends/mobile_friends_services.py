"""

移动端好友模块业务逻辑服务

"""



import datetime

from config.database import BaseMySql

from modules.mobile.mobile_friends.mobile_friends_models import MobileFriendsModel





class MobileFriendsService:

    """移动端好友业务逻辑服务"""

    

    def __init__(self):

        self.mobile_friends_model = MobileFriendsModel()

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

    

    def get_friend_list(self, user_id, page, page_size):

        """获取好友列表"""

        offset = (page - 1) * page_size

        friends = self.mobile_friends_model.get_friend_list(user_id, page_size, offset)

        total = self.mobile_friends_model.get_friend_count(user_id)

        has_more = len(friends) == page_size and (page * page_size) < total

        

        return self.format_response(data={

            'friends': friends,

            'has_more': has_more,

            'total': total

        })

    

    def send_friend_request(self, user_id, friend_id, message):

        """发送好友请求"""

        if user_id == friend_id:

            return self.format_error(400, '不能添加自己为好友')

        

        friend = self.db.select_one('users', fields=['id'], where='id = %s', where_params=(friend_id,))

        if not friend:

            return self.format_error(404, '用户不存在')

        

        existing_status = self.mobile_friends_model.get_friend_status(user_id, friend_id)

        if existing_status:

            if existing_status['status'] == 'accepted':

                return self.format_error(400, '你们已经是好友了')

            elif existing_status['status'] == 'pending':

                return self.format_error(400, '好友请求已发送，等待对方验证')

        

        request_id = self.mobile_friends_model.send_friend_request(user_id, friend_id, message)

        

        return self.format_response(data={'request_id': request_id}, message='好友请求已发送')

    

    def check_friend_status(self, user_id, friend_id):

        """检查好友状态"""

        if user_id == friend_id:

            return self.format_response(data={'status': 'self', 'is_friend': True})

        

        friend_status = self.mobile_friends_model.get_friend_status(user_id, friend_id)

        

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

        

        friend_status = self.mobile_friends_model.get_friend_status(user_id, friend_id)

        if not friend_status or friend_status['status'] != 'accepted':

            return self.format_error(404, '好友关系不存在')

        

        self.mobile_friends_model.delete_friend(user_id, friend_id)

        return self.format_response(message='好友删除成功')

    

    def get_friend_requests(self, user_id, page, page_size):

        """获取好友请求列表"""

        offset = (page - 1) * page_size

        requests = self.mobile_friends_model.get_friend_requests(user_id, page_size, offset)

        total = self.mobile_friends_model.get_friend_requests_count(user_id)

        has_more = len(requests) == page_size and (page * page_size) < total

        

        return self.format_response(data={

            'requests': requests,

            'has_more': has_more,

            'total': total

        })

    

    def handle_friend_request(self, user_id, request_id, action):

        """处理好友请求"""

        friend_request = self.db.select_one(

            'user_friends',

            where='id = %s AND friend_id = %s AND status = %s',

            where_params=(request_id, user_id, 'pending')

        )

        

        if not friend_request:

            return self.format_error(404, '好友请求不存在')

        

        if action == 'accept':

            self.mobile_friends_model.update_friend_request(request_id, 'accepted')

            return self.format_response(data={'request_id': request_id, 'status': 'accept'}, message='好友请求已接受')

        else:

            self.mobile_friends_model.update_friend_request(request_id, 'rejected')

            return self.format_response(data={'request_id': request_id, 'status': 'reject'}, message='好友请求已拒绝')

