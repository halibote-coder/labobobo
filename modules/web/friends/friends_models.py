"""


PC端好友模块数据模型


"""





from config.database import BaseMySql








class FriendsModel:


    """好友数据模型"""


    


    def __init__(self):


        self.db = BaseMySql()


    


    def get_friend_list(self, user_id, page=1, page_size=20):


        """获取好友列表"""


        offset = (page - 1) * page_size


        


        query = '''


            SELECT u.id, 


                   u.username, 


                   u.avatar, 


                   u.bio, 


                   u.location,


                   uf.status, 


                   uf.created_at as friend_since,


                   0 as mutual_friends


            FROM user_friends uf


            JOIN users u ON uf.friend_id = u.id


            WHERE uf.user_id = %s AND uf.status = %s


            UNION


            SELECT u.id, 


                   u.username, 


                   u.avatar, 


                   u.bio, 


                   u.location,


                   uf.status, 


                   uf.created_at as friend_since,


                   0 as mutual_friends


            FROM user_friends uf


            JOIN users u ON uf.user_id = u.id


            WHERE uf.friend_id = %s AND uf.status = %s


            ORDER BY friend_since DESC


            LIMIT %s OFFSET %s


        '''


        


        return self.db.query(query, (user_id, 'accepted', user_id, 'accepted', page_size, offset))


    


    def get_friend_requests(self, user_id, page=1, page_size=20):


        """获取收到的好友请求列表"""


        offset = (page - 1) * page_size


        


        query = '''


            SELECT uf.*, u.username, u.avatar, u.email, u.bio


            FROM user_friends uf


            JOIN users u ON uf.user_id = u.id


            WHERE uf.friend_id = %s AND uf.status = 'pending'


            ORDER BY uf.created_at DESC


            LIMIT %s OFFSET %s


        '''


        


        return self.db.query(query, (user_id, page_size, offset))


    


    def get_friend_request(self, request_id, user_id):


        """获取好友请求详情"""


        return self.db.query_one(


            'SELECT * FROM user_friends WHERE id = %s AND friend_id = %s AND status = %s',


            (request_id, user_id, 'pending')


        )


    


    def get_friend_status(self, user_id, friend_id):


        """检查好友状态"""


        return self.db.query_one(


            'SELECT * FROM user_friends WHERE (user_id = %s AND friend_id = %s) OR (user_id = %s AND friend_id = %s)',


            (user_id, friend_id, friend_id, user_id)


        )


    


    def get_friend_relationship(self, user_id, friend_id):


        """获取好友关系"""


        return self.db.query_one(


            'SELECT * FROM user_friends WHERE ((user_id = %s AND friend_id = %s) OR (user_id = %s AND friend_id = %s)) AND status = %s',


            (user_id, friend_id, friend_id, user_id, 'accepted')


        )


    


    def get_recommendations(self, user_id, page=1, page_size=20):


        """获取推荐好友列表"""


        offset = (page - 1) * page_size


        


        query = '''


            SELECT u.id, 


                   u.username, 


                   u.avatar, 


                   u.bio, 


                   u.location, 


                   COUNT(DISTINCT f2.user_id) as mutual_friends


            FROM users u


            JOIN user_friends f1 ON f1.friend_id = u.id


            JOIN user_friends f2 ON f2.user_id = f1.user_id


            WHERE u.id != %s


              AND u.id NOT IN (


                SELECT friend_id FROM user_friends WHERE user_id = %s AND status = 'accepted'


                UNION


                SELECT user_id FROM user_friends WHERE friend_id = %s AND status = 'accepted'


              )


              AND f2.user_id = %s


              AND f1.status = 'accepted'


              AND f2.status = 'accepted'


            GROUP BY u.id, u.username, u.avatar, u.bio, u.location


            ORDER BY mutual_friends DESC


            LIMIT %s OFFSET %s


        '''


        


        return self.db.query(query, (user_id, user_id, user_id, user_id, page_size, offset))


    


    def create_friend_request(self, user_id, friend_id, message):


        """创建好友请求"""


        request_data = {


            'user_id': user_id,


            'friend_id': friend_id,


            'status': 'pending',


            'message': message


        }


        return self.db.insert('user_friends', request_data)


    


    def update_friend_request(self, request_id, status):


        """更新好友请求状态"""


        update_data = {


            'status': status


        }


        return self.db.update('user_friends', update_data, where='id = %s', where_params=(request_id,))


    


    def delete_friend(self, user_id, friend_id):


        """删除好友关系"""


        return self.db.delete_one(


            'user_friends',


            where='((user_id = %s AND friend_id = %s) OR (user_id = %s AND friend_id = %s))',


            where_params=(user_id, friend_id, friend_id, user_id)


        )


    


    def get_friend_groups(self, user_id):


        """获取好友分组"""


        query = '''


            SELECT fg.*,


                   COUNT(ufg.user_id) as friend_count


            FROM friend_groups fg


            LEFT JOIN user_friend_groups ufg ON fg.id = ufg.group_id


            WHERE fg.user_id = %s


            GROUP BY fg.id, fg.name, fg.description, fg.created_at, fg.updated_at


            ORDER BY fg.created_at DESC


        '''


        return self.db.query(query, (user_id,))


    


    def get_friend_group(self, group_id, user_id):


        """获取好友分组详情"""


        return self.db.query_one(


            'SELECT * FROM friend_groups WHERE id = %s AND user_id = %s',


            (group_id, user_id)


        )


    


    def create_friend_group(self, user_id, name, description):


        """创建好友分组"""


        group_data = {


            'user_id': user_id,


            'name': name,


            'description': description


        }


        return self.db.insert('friend_groups', group_data)


    


    def update_friend_group(self, group_id, user_id, update_data):


        """更新好友分组"""


        return self.db.update('friend_groups', update_data, where='id = %s AND user_id = %s', where_params=(group_id, user_id))


    


    def delete_friend_group(self, group_id, user_id):


        """删除好友分组"""


        return self.db.delete_one('friend_groups', where='id = %s AND user_id = %s', where_params=(group_id, user_id))


    


    def delete_user_friend_groups(self, group_id):


        """删除分组关联"""


        return self.db.delete_one('user_friend_groups', where='group_id = %s', where_params=(group_id,))


    


    def get_user_friend_group(self, group_id, friend_id):


        """检查用户是否在分组中"""


        return self.db.query_one(


            'SELECT * FROM user_friend_groups WHERE group_id = %s AND user_id = %s',


            (group_id, friend_id)


        )


    


    def add_friend_to_group(self, group_id, friend_id):


        """将好友添加到分组"""


        data = {


            'group_id': group_id,


            'user_id': friend_id


        }


        return self.db.insert('user_friend_groups', data)


    


    def remove_friend_from_group(self, group_id, friend_id):


        """从分组中移除好友"""


        return self.db.delete_one('user_friend_groups', where='group_id = %s AND user_id = %s', where_params=(group_id, friend_id))


    


    def get_group_friends(self, group_id, user_id):


        """获取分组中的好友"""


        query = '''


            SELECT u.*, ufg.group_id


            FROM user_friend_groups ufg


            JOIN users u ON ufg.user_id = u.id


            WHERE ufg.group_id = %s


            ORDER BY u.username ASC


        '''


        return self.db.query(query, (group_id,))


