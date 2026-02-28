"""


动态模块服务层


"""





import datetime


from common.base_service import BaseService


from modules.web.mood.mood_models import MoodModel








class MoodService(BaseService):


    """心情业务逻辑服务"""





    def __init__(self):


        self.mood_model = MoodModel()





    def get_user_moods(self, user_id, limit=None, offset=None):


        """获取用户的所有心情"""


        moods = self.mood_model.get_by_user(user_id, limit=limit, offset=offset)


        return self.format_response(data={'moods': moods})





    def get_mood_by_id(self, mood_id, user_id):


        """根据ID获取心情"""


        mood = self.mood_model.get_by_id_and_user(mood_id, user_id)


        if not mood:


            return self.format_error(404, 'Mood not found')


        return self.format_response(data={'mood': mood})





    def create_mood(self, user_id, mood_data):


        """创建心情"""


        required_fields = ['content']


        is_valid, error_msg = self.validate_required_fields(mood_data, required_fields)


        if not is_valid:


            return self.format_error(400, error_msg)





        mood_data['user_id'] = user_id


        mood_id = self.mood_model.create(mood_data)


        mood_data['id'] = mood_id





        return self.format_response(data={'mood': mood_data})





    def update_mood(self, mood_id, user_id, mood_data):


        """更新心情"""


        mood = self.mood_model.get_by_id_and_user(mood_id, user_id)


        if not mood:


            return self.format_error(404, 'Mood not found')





        self.mood_model.update(mood_data, 'id = %s AND user_id = %s', (mood_id, user_id))


        return self.format_response(data={'mood': mood_data})





    def delete_mood(self, mood_id, user_id):


        """删除心情"""


        mood = self.mood_model.get_by_id_and_user(mood_id, user_id)


        if not mood:


            return self.format_error(404, 'Mood not found')





        self.mood_model.delete_by_id_and_user(mood_id, user_id)


        return self.format_response(message='Mood deleted successfully')





    def get_recent_moods(self, user_id, limit=10):


        """获取最近的心情记录"""


        moods = self.mood_model.get_recent_moods(user_id, limit)


        return self.format_response(data={'moods': moods})





    def get_mood_stats(self, user_id, days=7):


        """获取心情统计"""


        stats = self.mood_model.get_mood_stats(user_id, days)


        return self.format_response(data={'stats': stats})





    def get_public_moods(self, page=1, page_size=10):


        """获取公开的心情"""


        moods = self.mood_model.get_public_moods(page, page_size)


        return self.format_response(data={'moods': moods})





    def get_friends_moods(self, user_id, page=1, page_size=10):


        """获取好友的心情"""


        moods = self.mood_model.get_friends_moods(user_id, page, page_size)


        return self.format_response(data={'moods': moods})





    def increment_likes(self, mood_id):


        """增加点赞数"""


        self.mood_model.increment_likes(mood_id)


        return self.format_response(message='点赞数增加成功')





    def decrement_likes(self, mood_id):


        """减少点赞数"""


        self.mood_model.decrement_likes(mood_id)


        return self.format_response(message='点赞数减少成功')





    def increment_comments(self, mood_id):


        """增加评论数"""


        self.mood_model.increment_comments(mood_id)


        return self.format_response(message='评论数增加成功')





    def decrement_comments(self, mood_id):


        """减少评论数"""


        self.mood_model.decrement_comments(mood_id)


        return self.format_response(message='评论数减少成功')





    def increment_views(self, mood_id):


        """增加浏览数"""


        self.mood_model.increment_views(mood_id)


        return self.format_response(message='浏览数增加成功')


