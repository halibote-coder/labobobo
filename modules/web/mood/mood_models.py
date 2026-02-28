"""


动态模块数据模型


"""





from common.base_model import BaseModel








class MoodModel(BaseModel):


    """心情数据模型"""





    def __init__(self):


        super().__init__('mood')





    def get_by_user(self, user_id, order_by='created_at DESC', limit=None, offset=None):


        """获取用户的所有心情"""


        return self.get_all(where='user_id = %s', where_params=(user_id,),


                          order_by=order_by, limit=limit, offset=offset)





    def get_by_id_and_user(self, mood_id, user_id):


        """根据ID和用户ID获取心情"""


        return self.db.select_one('mood', where='id = %s AND user_id = %s', where_params=(mood_id, user_id))





    def get_by_date(self, user_id, date):


        """获取指定日期的心情"""


        return self.db.select('mood',


                             where='user_id = %s AND DATE(created_at) = %s',


                             where_params=(user_id, date),


                             order_by='created_at DESC')





    def get_recent_moods(self, user_id, limit=10):


        """获取最近的心情记录"""


        return self.get_by_user(user_id, limit=limit)





    def delete_by_id_and_user(self, mood_id, user_id):


        """根据ID和用户ID删除心情"""


        return self.delete('id = %s AND user_id = %s', (mood_id, user_id))





    def get_mood_stats(self, user_id, days=7):


        """获取心情统计"""


        return self.db.query_one('''


            SELECT 


                COUNT(*) as total,


                AVG(mood_level) as avg_mood,


                MAX(mood_level) as max_mood,


                MIN(mood_level) as min_mood


            FROM mood 


            WHERE user_id = %s 


            AND created_at >= DATE_SUB(NOW(), INTERVAL %s DAY)


        ''', (user_id, days))





    def get_public_moods(self, page=1, page_size=10):


        """获取公开的心情"""


        offset = (page - 1) * page_size


        return self.db.select('mood',


                             where='visibility = %s',


                             where_params=('public',),


                             order_by='created_at DESC',


                             limit=page_size,


                             offset=offset)





    def get_friends_moods(self, user_id, page=1, page_size=10):


        """获取好友的心情"""


        offset = (page - 1) * page_size


        return self.db.query('''


            SELECT m.* 


            FROM mood m


            INNER JOIN user_friends uf ON m.user_id = uf.friend_id


            WHERE uf.user_id = %s AND uf.status = 'accepted'


            AND m.visibility IN ('public', 'friends')


            ORDER BY m.created_at DESC


            LIMIT %s OFFSET %s


        ''', (user_id, page_size, offset))





    def increment_likes(self, mood_id):


        """增加点赞数"""


        return self.db.increment('mood', 'likes', where='id = %s', where_params=(mood_id,))





    def decrement_likes(self, mood_id):


        """减少点赞数"""


        return self.db.increment('mood', 'likes', where='id = %s', where_params=(mood_id,), decrement=True)





    def increment_comments(self, mood_id):


        """增加评论数"""


        return self.db.increment('mood', 'comments', where='id = %s', where_params=(mood_id,))





    def decrement_comments(self, mood_id):


        """减少评论数"""


        return self.db.increment('mood', 'comments', where='id = %s', where_params=(mood_id,), decrement=True)





    def increment_views(self, mood_id):


        """增加浏览数"""


        return self.db.increment('mood', 'views', where='id = %s', where_params=(mood_id,))


