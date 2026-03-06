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

        user_data = {
            'id': user['id'],
            'username': user['username'],
            'email': user['email'],
            'phone': user.get('phone', ''),
            'avatar': user.get('avatar', ''),
            'bio': user.get('bio', ''),
            'gender': user.get('gender', 0),
            'birthday': user.get('birthday', ''),
            'location': user.get('location', ''),
            'occupation': user.get('occupation', ''),
            'website': user.get('website', ''),
            'created_at': user['created_at'].strftime('%Y-%m-%d %H:%M:%S') if user.get('created_at') else ''
        }

        return self.format_response(data={'user': user_data})

    def get_user_profile(self, current_user_id, user_id):
        """获取指定用户的资料"""
        user = self.mobile_user_model.get_user(user_id)

        if not user:
            return self.format_error(404, '用户不存在')

        user_data = {
            'id': user['id'],
            'username': user['username'],
            'email': user['email'],
            'avatar': user.get('avatar', ''),
            'bio': user.get('bio', ''),
            'gender': user.get('gender', 0),
            'location': user.get('location', ''),
            'occupation': user.get('occupation', ''),
            'website': user.get('website', ''),
            'achievement_points': user.get('achievement_points', 0),
            'is_verified': user.get('is_verified', 0),
            'member_level': user.get('member_level', 'normal'),
            'created_at': user['created_at'].strftime('%Y-%m-%d %H:%M:%S') if user.get('created_at') else '',
            'updated_at': user['updated_at'].strftime('%Y-%m-%d %H:%M:%S') if user.get('updated_at') else ''
        }

        moods_count = self.db.count('mood', where='user_id = %s', where_params=(user_id,))
        following_count = self.db.count('user_follows', where='user_id = %s', where_params=(user_id,))
        followers_count = self.db.count('user_follows', where='following_id = %s', where_params=(user_id,))
        friends_count = self.db.count(
            'user_friends',
            where='(user_id = %s OR friend_id = %s) AND status = %s',
            where_params=(user_id, user_id, 'accepted')
        )

        is_following = False
        if current_user_id != user_id:
            existing_follow = self.db.select_one(
                'user_follows',
                where='user_id = %s AND following_id = %s',
                where_params=(current_user_id, user_id)
            )
            is_following = existing_follow is not None

        friend_status = 'none'
        is_friend = False
        if current_user_id != user_id:
            friend = self.db.select_one(
                'user_friends',
                where='((user_id = %s AND friend_id = %s) OR (user_id = %s AND friend_id = %s))',
                where_params=(current_user_id, user_id, user_id, current_user_id)
            )
            if friend:
                friend_status = friend.get('status', 'none')
                is_friend = friend_status == 'accepted'

        stats = {
            'moods_count': moods_count,
            'following_count': following_count,
            'followers_count': followers_count,
            'friends_count': friends_count,
            'is_following': is_following,
            'friend_status': friend_status,
            'is_friend': is_friend
        }

        user_data.update(stats)

        return self.format_response(data=user_data)

    def update_profile(self, user_id, data):
        """更新用户资料"""
        update_data = {}

        if 'username' in data:
            update_data['username'] = data['username']
        if 'email' in data:
            update_data['email'] = data['email']
        if 'phone' in data:
            update_data['phone'] = data['phone']
        if 'bio' in data:
            update_data['bio'] = data['bio']
        if 'gender' in data:
            update_data['gender'] = data['gender']
        if 'birthday' in data:
            update_data['birthday'] = data['birthday']
        if 'location' in data:
            update_data['location'] = data['location']
        if 'occupation' in data:
            update_data['occupation'] = data['occupation']
        if 'website' in data:
            update_data['website'] = data['website']
        if 'avatar' in data:
            update_data['avatar'] = data['avatar']

        if not update_data:
            return self.format_error(400, '没有要更新的字段')

        self.mobile_user_model.update_user(user_id, update_data)

        return self.format_response(message='更新用户资料成功')

    def update_avatar(self, user_id, avatar_url):
        """更新头像"""
        self.mobile_user_model.update_user(user_id, {'avatar': avatar_url})

        return self.format_response(message='头像更新成功', data={'avatar': avatar_url})

    def get_stats(self, user_id):
        """获取用户统计信息"""
        stats = self.mobile_user_model.get_user_stats(user_id)

        return self.format_response(data={
            'moods_count': stats.get('moods_count', 0),
            'following_count': stats.get('following_count', 0),
            'followers_count': stats.get('followers_count', 0)
        })

    def get_user_stats(self, user_id):
        """获取指定用户的统计信息"""
        user = self.mobile_user_model.get_user(user_id)
        if not user:
            return self.format_error(404, '用户不存在')

        moods_count = self.db.count('mood', where='user_id = %s', where_params=(user_id,))

        total_likes = self.db.count(
            'mood_likes',
            where='mood_id IN (SELECT id FROM mood WHERE user_id = %s)',
            where_params=(user_id,)
        )

        total_comments = self.db.count(
            'mood_comments',
            where='mood_id IN (SELECT id FROM mood WHERE user_id = %s)',
            where_params=(user_id,)
        )

        following_count = self.db.count('user_follows', where='user_id = %s', where_params=(user_id,))

        followers_count = self.db.count('user_follows', where='following_id = %s', where_params=(user_id,))

        friends_count = self.db.count(
            'user_friends',
            where='(user_id = %s OR friend_id = %s) AND status = %s',
            where_params=(user_id, user_id, 'accepted')
        )

        stats = {
            'moods_count': moods_count,
            'total_likes': total_likes,
            'total_comments': total_comments,
            'following_count': following_count,
            'followers_count': followers_count,
            'friends_count': friends_count
        }

        return self.format_response(data=stats)

    def get_settings(self, user_id):
        """获取用户设置"""
        settings = self.mobile_user_model.get_settings(user_id)

        return self.format_response(data={'settings': settings})

    def update_settings(self, user_id, data):
        """更新用户设置"""
        update_data = {}

        if 'privacy_level' in data:
            update_data['privacy_level'] = data['privacy_level']
        if 'notification_enabled' in data:
            update_data['notification_enabled'] = data['notification_enabled']
        if 'theme' in data:
            update_data['theme'] = data['theme']

        if not update_data:
            return self.format_error(400, '没有要更新的字段')

        self.mobile_user_model.update_settings(user_id, update_data)

        return self.format_response(message='更新设置成功')

    def follow_user(self, user_id, following_id):
        """关注用户"""
        if user_id == following_id:
            return self.format_error(400, '不能关注自己')

        existing_follow = self.mobile_user_model.check_follow(user_id, following_id)

        if existing_follow:
            return self.format_error(400, '已经关注该用户')

        self.mobile_user_model.create_follow(user_id, following_id)
        
        sender = self.db.select_one('users', fields=['username'], where='id = %s', where_params=(user_id,))
        sender_name = sender.get('username', '用户') if sender else '用户'
        message_data = {
            'sender_id': user_id,
            'receiver_id': following_id,
            'subject': '关注通知',
            'content': f'{sender_name}关注了你',
            'is_read': 0,
            'is_deleted_by_sender': 0,
            'is_deleted_by_receiver': 0,
            'created_at': datetime.datetime.now()
        }
        self.db.insert('messages', message_data)

        return self.format_response(message='关注成功')

    def unfollow_user(self, user_id, following_id):
        """取消关注"""
        follow = self.mobile_user_model.check_follow(user_id, following_id)

        if not follow:
            return self.format_error(404, '未关注该用户')

        self.mobile_user_model.delete_follow(user_id, following_id)

        return self.format_response(message='取消关注成功')

    def get_followers(self, user_id, page=1, page_size=20):
        """获取粉丝列表"""
        followers = self.mobile_user_model.get_followers(user_id, page, page_size)

        return self.format_response(data={
            'followers': followers,
            'has_more': len(followers) == page_size
        })

    def get_following(self, user_id, page=1, page_size=20):
        """获取关注列表"""
        following = self.mobile_user_model.get_following(user_id, page, page_size)

        return self.format_response(data={
            'following': following,
            'has_more': len(following) == page_size
        })

    def get_notifications(self, user_id, page=1, page_size=20):
        """获取通知列表"""
        notifications = self.mobile_user_model.get_notifications(user_id, page, page_size)

        return self.format_response(data={
            'notifications': notifications,
            'has_more': len(notifications) == page_size
        })

    def mark_notification_read(self, user_id, notification_id):
        """标记通知为已读"""
        notification = self.mobile_user_model.get_notification(notification_id, user_id)

        if not notification:
            return self.format_error(404, '通知不存在')

        self.mobile_user_model.mark_notification_read(notification_id)

        return self.format_response(message='标记成功')

    def mark_all_notifications_read(self, user_id):
        """标记所有通知为已读"""
        self.mobile_user_model.mark_all_notifications_read(user_id)

        return self.format_response(message='标记成功')

    def search_users(self, user_id, keyword, page=1, page_size=20):
        """搜索用户"""
        users = self.mobile_user_model.search_users(keyword, page, page_size)

        return self.format_response(data={
            'users': users,
            'has_more': len(users) == page_size
        })
