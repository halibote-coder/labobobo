"""

移动端好友模块数据模型

"""



import datetime

from config.database import BaseMySql








class MobileFriendsModel:


    """移动端好友数据模型"""


    


    def __init__(self):


        self.db = BaseMySql()


    


    def get_friend_list(self, user_id, page_size, offset):


        """获取好友列表"""


        query = '''


                SELECT u.id, u.username, u.avatar, u.bio, u.location, u.is_verified, u.member_level, uf.status, uf.created_at as friend_since


                FROM user_friends uf


                JOIN users u ON uf.friend_id = u.id


                WHERE uf.user_id = %s AND uf.status = %s


                UNION


                SELECT u.id, u.username, u.avatar, u.bio, u.location, u.is_verified, u.member_level, uf.status, uf.created_at as friend_since


                FROM user_friends uf


                JOIN users u ON uf.user_id = u.id


                WHERE uf.friend_id = %s AND uf.status = %s


                ORDER BY friend_since DESC


                LIMIT %s OFFSET %s


                '''


        return self.db.query(query, (user_id, 'accepted', user_id, 'accepted', page_size, offset))


    


    def get_friend_count(self, user_id):


        """获取好友数量"""


        count_query = '''


                      SELECT COUNT(*) as count


                      FROM user_friends uf


                      JOIN users u ON uf.friend_id = u.id


                      WHERE uf.user_id = %s AND uf.status = %s


                      UNION


                      SELECT COUNT(*) as count


                      FROM user_friends uf


                      JOIN users u ON uf.user_id = u.id


                      WHERE uf.friend_id = %s AND uf.status = %s


                      '''


        count_results = self.db.query(count_query, (user_id, 'accepted', user_id, 'accepted'))


        return sum(result['count'] for result in count_results) if count_results else 0


    


    def get_friend_status(self, user_id, friend_id):


        """获取好友状态"""


        return self.db.select_one(


            'user_friends',


            fields=['status'],


            where='(user_id = %s AND friend_id = %s) OR (user_id = %s AND friend_id = %s)',


            where_params=(user_id, friend_id, friend_id, user_id)


        )


    


    def send_friend_request(self, user_id, friend_id, message):
        """发送好友请求"""
        request_data = {
            'user_id': user_id,
            'friend_id': friend_id,
            'status': 'pending',
            'message': message if message else '',
            'updated_at': datetime.date.today()
        }
        return self.db.insert('user_friends', request_data)


    


    def get_friend_requests(self, user_id, page_size, offset):
        """获取好友请求列表"""
        return self.db.select_join(
            table='user_friends uf',
            joins=[{'table': 'users u', 'on': 'uf.user_id = u.id', 'type': 'INNER'}],
            fields='uf.*, u.username, u.avatar, u.email, u.bio, u.is_verified, u.member_level',
            where='uf.friend_id = %s AND uf.status = %s',
            where_params=(user_id, 'pending'),
            order_by='uf.created_at DESC',
            limit=page_size,
            offset=offset
        )


    


    def get_friend_requests_count(self, user_id):


        """获取好友请求数量"""


        return self.db.count('user_friends', where='friend_id = %s AND status = %s', where_params=(user_id, 'pending'))


    


    def update_friend_request(self, request_id, status):


        """更新好友请求状态"""


        return self.db.update('user_friends', {'status': status}, where='id = %s', where_params=(request_id,))


    


    def delete_friend(self, user_id, friend_id):


        """删除好友"""


        return self.db.delete_one('user_friends', where='(user_id = %s AND friend_id = %s) OR (user_id = %s AND friend_id = %s)', where_params=(user_id, friend_id, friend_id, user_id))


