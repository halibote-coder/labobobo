"""


用户模块数据模型


"""





from common.base_model import BaseModel








class UserModel(BaseModel):


    """用户数据模型"""





    def __init__(self):


        super().__init__('users')





    def get_by_username(self, username):


        """根据用户名获取用户"""


        return self.db.select_one('users', where='username = %s', where_params=(username,))





    def get_by_email(self, email):


        """根据邮箱获取用户"""


        return self.db.select_one('users', where='email = %s', where_params=(email,))





    def get_by_id(self, user_id):


        """根据ID获取用户"""


        return self.db.select_one('users', where='id = %s', where_params=(user_id,))





    def get_by_openid(self, openid):


        """根据微信openid获取用户"""


        return self.db.select_one('users', where='wechat_openid = %s', where_params=(openid,))





    def search_users(self, keyword, page=1, page_size=20):


        """搜索用户"""


        offset = (page - 1) * page_size


        search_pattern = f'%{keyword}%'


        


        return self.db.query('''


            SELECT id, username, avatar, bio, location


            FROM users


            WHERE username LIKE %s


               OR email LIKE %s


               OR bio LIKE %s


            ORDER BY username ASC


            LIMIT %s OFFSET %s


        ''', (search_pattern, search_pattern, search_pattern, page_size, offset))





    def update_profile(self, user_id, profile_data):


        """更新用户资料"""


        return self.update(profile_data, 'id = %s', (user_id,))





    def update_password(self, user_id, password_hash):


        """更新用户密码"""


        return self.update({'password_hash': password_hash}, 'id = %s', (user_id,))





    def update_avatar(self, user_id, avatar_url):


        """更新用户头像"""


        return self.update({'avatar': avatar_url}, 'id = %s', (user_id,))





    def increment_achievement_points(self, user_id, points):


        """增加成就积分"""


        return self.db.increment('users', 'achievement_points', where='id = %s', where_params=(user_id,), increment=points)








class UserFollowModel(BaseModel):


    """用户关注数据模型"""





    def __init__(self):


        super().__init__('user_follows')





    def get_following(self, user_id, page=1, page_size=20):


        """获取用户关注列表"""


        offset = (page - 1) * page_size


        return self.db.query('''


            SELECT u.id, u.username, u.avatar, u.bio


            FROM user_follows uf


            INNER JOIN users u ON uf.following_id = u.id


            WHERE uf.user_id = %s


            ORDER BY uf.created_at DESC


            LIMIT %s OFFSET %s


        ''', (user_id, page_size, offset))





    def get_followers(self, user_id, page=1, page_size=20):


        """获取用户粉丝列表"""


        offset = (page - 1) * page_size


        return self.db.query('''


            SELECT u.id, u.username, u.avatar, u.bio


            FROM user_follows uf


            INNER JOIN users u ON uf.user_id = u.id


            WHERE uf.following_id = %s


            ORDER BY uf.created_at DESC


            LIMIT %s OFFSET %s


        ''', (user_id, page_size, offset))





    def is_following(self, user_id, following_id):


        """检查是否已关注"""


        return self.db.select_one(


            'user_follows',


            where='user_id = %s AND following_id = %s',


            where_params=(user_id, following_id)


        )





    def follow(self, user_id, following_id):


        """关注用户"""


        return self.create({


            'user_id': user_id,


            'following_id': following_id


        })





    def unfollow(self, user_id, following_id):


        """取消关注"""


        return self.delete('user_id = %s AND following_id = %s', (user_id, following_id))





    def get_following_count(self, user_id):


        """获取关注数量"""


        return self.count('user_id = %s', (user_id,))





    def get_followers_count(self, user_id):


        """获取粉丝数量"""


        return self.count('following_id = %s', (user_id,))


