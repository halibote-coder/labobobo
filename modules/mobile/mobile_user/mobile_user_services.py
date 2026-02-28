"""


移动端用户模块业务逻辑服务


"""





import datetime


import os


import uuid


from werkzeug.utils import secure_filename


from config.database import BaseMySql


from modules.mobile.mobile_user.mobile_user_models import MobileUserModel








class MobileUserService:


    """移动端用户业务逻辑服务"""


    


    def __init__(self):


        self.mobile_user_model = MobileUserModel()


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


    


    def get_profile(self, user_id):


        """获取用户资料"""


        user = self.mobile_user_model.get_user(user_id)


        


        if not user:


            return self.format_error(404, '用户不存在')


        


        stats = self.mobile_user_model.get_user_stats(user_id)


        


        profile_data = dict(user)


        profile_data['moods_count'] = stats.get('moods_count', 0) if stats else 0


        profile_data['followers_count'] = stats.get('followers_count', 0) if stats else 0


        profile_data['following_count'] = stats.get('following_count', 0) if stats else 0


        


        return self.format_response(data=profile_data)


    


    def update_profile(self, user_id, update_data):


        """更新用户资料"""


        self.mobile_user_model.update_user(user_id, update_data)


        return self.format_response(message='资料更新成功')


    


    def follow_user(self, user_id, following_id):


        """关注用户"""


        if user_id == following_id:


            return self.format_error(400, '不能关注自己')


        


        existing = self.mobile_user_model.check_follow(user_id, following_id)


        if existing:


            return self.format_error(400, '已经关注过该用户')


        


        self.mobile_user_model.follow_user(user_id, following_id)


        return self.format_response(message='关注成功')


    


    def unfollow_user(self, user_id, following_id):


        """取消关注"""


        if user_id == following_id:


            return self.format_error(400, '不能取消关注自己')


        


        existing = self.mobile_user_model.check_follow(user_id, following_id)


        if not existing:


            return self.format_error(400, '未关注该用户')


        


        self.mobile_user_model.unfollow_user(user_id, following_id)


        return self.format_response(message='取消关注成功')


