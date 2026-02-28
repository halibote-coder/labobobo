"""
用户模块服务层
"""

import datetime
from flask_bcrypt import Bcrypt
from common.base_service import BaseService
from modules.web.user.user_models import UserModel, UserFollowModel


class UserService(BaseService):
    """用户业务逻辑服务"""

    def __init__(self):
        self.user_model = UserModel()
        self.follow_model = UserFollowModel()
        self.bcrypt = Bcrypt()





    def get_user_by_id(self, user_id):


        """根据ID获取用户"""


        user = self.user_model.get_by_id(user_id)


        if not user:


            return self.format_error(404, 'User not found')


        return self.format_response(data={'user': user})





    def get_user_by_username(self, username):


        """根据用户名获取用户"""


        user = self.user_model.get_by_username(username)


        if not user:


            return self.format_error(404, 'User not found')


        return self.format_response(data={'user': user})





    def get_user_by_email(self, email):


        """根据邮箱获取用户"""


        user = self.user_model.get_by_email(email)


        if not user:


            return self.format_error(404, 'User not found')


        return self.format_response(data={'user': user})





    def update_profile(self, user_id, profile_data):


        """更新用户资料"""


        user = self.user_model.get_by_id(user_id)


        if not user:


            return self.format_error(404, 'User not found')





        allowed_fields = ['username', 'email', 'bio', 'gender', 'location', 'occupation', 'website']


        update_data = {}





        for field in allowed_fields:


            if field in profile_data:


                update_data[field] = profile_data[field]





        if not update_data:


            return self.format_error(400, 'No valid fields to update')





        self.user_model.update_profile(user_id, update_data)


        return self.format_response(message='Profile updated successfully')





    def update_password(self, user_id, old_password, new_password):


        """更新用户密码"""


        user = self.user_model.get_by_id(user_id)


        if not user:


            return self.format_error(404, 'User not found')





        if not self.verify_password(user, old_password):


            return self.format_error(400, 'Old password is incorrect')





        hashed_password = self.bcrypt.generate_password_hash(new_password).decode('utf-8')


        self.user_model.update_password(user_id, hashed_password)


        return self.format_response(message='Password updated successfully')





    def update_avatar(self, user_id, avatar_url):


        """更新用户头像"""


        user = self.user_model.get_by_id(user_id)


        if not user:


            return self.format_error(404, 'User not found')





        self.user_model.update_avatar(user_id, avatar_url)


        return self.format_response(data={'avatar': avatar_url})





    def follow_user(self, user_id, following_id):


        """关注用户"""


        if user_id == following_id:


            return self.format_error(400, 'Cannot follow yourself')





        target_user = self.user_model.get_by_id(following_id)


        if not target_user:


            return self.format_error(404, 'User not found')





        if self.follow_model.is_following(user_id, following_id):


            return self.format_error(400, 'Already following this user')





        self.follow_model.follow(user_id, following_id)


        return self.format_response(message='Followed successfully')





    def unfollow_user(self, user_id, following_id):


        """取消关注用户"""


        if user_id == following_id:


            return self.format_error(400, 'Cannot unfollow yourself')





        if not self.follow_model.is_following(user_id, following_id):


            return self.format_error(400, 'Not following this user')





        self.follow_model.unfollow(user_id, following_id)


        return self.format_response(message='Unfollowed successfully')





    def get_following(self, user_id, page=1, page_size=20):


        """获取关注列表"""


        following = self.follow_model.get_following(user_id, page, page_size)


        return self.format_response(data={'following': following})





    def get_followers(self, user_id, page=1, page_size=20):


        """获取粉丝列表"""


        followers = self.follow_model.get_followers(user_id, page, page_size)


        return self.format_response(data={'followers': followers})





    def search_users(self, keyword, page=1, page_size=20):


        """搜索用户"""


        if not keyword:


            return self.format_error(400, 'Keyword is required')





        users = self.user_model.search_users(keyword, page, page_size)


        return self.format_response(data={'users': users})





    def get_user_stats(self, user_id):


        """获取用户统计"""


        user = self.user_model.get_by_id(user_id)


        if not user:


            return self.format_error(404, 'User not found')





        following_count = self.follow_model.get_following_count(user_id)


        followers_count = self.follow_model.get_followers_count(user_id)





        stats = {


            'following_count': following_count,


            'followers_count': followers_count


        }





        return self.format_response(data={'stats': stats})





    def increment_achievement_points(self, user_id, points):


        """增加成就积分"""


        self.user_model.increment_achievement_points(user_id, points)


        return self.format_response(message='Achievement points added successfully')


