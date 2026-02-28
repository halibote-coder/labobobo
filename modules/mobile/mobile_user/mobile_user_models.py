"""


移动端用户模块数据模型


"""





from config.database import BaseMySql








class MobileUserModel:


    """移动端用户数据模型"""


    


    def __init__(self):


        self.db = BaseMySql()


    


    def get_user(self, user_id):


        """获取用户信息"""


        return self.db.select_one('users', where='id = %s', where_params=(user_id,))


    


    def update_user(self, user_id, update_data):


        """更新用户信息"""


        return self.db.update('users', update_data, where='id = %s', where_params=(user_id,))


    


    def get_user_stats(self, user_id):


        """获取用户统计信息"""


        return self.db.select_one(


            'users',


            fields='(SELECT COUNT(*) FROM mood WHERE user_id = %s) as moods_count, (SELECT COUNT(*) FROM user_follows WHERE user_id = %s) as following_count, (SELECT COUNT(*) FROM user_follows WHERE following_id = %s) as followers_count',


            where='id = %s',


            where_params=(user_id, user_id, user_id, user_id)


        )


    


    def check_follow(self, user_id, following_id):


        """检查是否关注"""


        return self.db.select_one(


            'user_follows',


            where='user_id = %s AND following_id = %s',


            where_params=(user_id, following_id)


        )


    


    def follow_user(self, user_id, following_id):


        """关注用户"""


        return self.db.insert('user_follows', {


            'user_id': user_id,


            'following_id': following_id


        })


    


    def unfollow_user(self, user_id, following_id):


        """取消关注"""


        return self.db.delete_one('user_follows', where='user_id = %s AND following_id = %s', where_params=(user_id, following_id))


