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
        moods_count = self.db.count('mood', where='user_id = %s', where_params=(user_id,))
        following_count = self.db.count('user_follows', where='user_id = %s', where_params=(user_id,))
        followers_count = self.db.count('user_follows', where='following_id = %s', where_params=(user_id,))

        return {
            'moods_count': moods_count,
            'following_count': following_count,
            'followers_count': followers_count
        }

    def check_follow(self, user_id, following_id):
        """检查是否关注"""
        return self.db.select_one(
            'user_follows',
            where='user_id = %s AND following_id = %s',
            where_params=(user_id, following_id)
        )

    def create_follow(self, user_id, following_id):
        """创建关注关系"""
        from datetime import datetime
        follow_data = {
            'user_id': user_id,
            'following_id': following_id,
            'created_at': datetime.now()
        }
        return self.db.insert('user_follows', follow_data)

    def delete_follow(self, user_id, following_id):
        """删除关注关系"""
        return self.db.delete_one('user_follows', where='user_id = %s AND following_id = %s', where_params=(user_id, following_id))

    def get_followers(self, user_id, page=1, page_size=20):
        """获取粉丝列表"""
        offset = (page - 1) * page_size

        query = '''
            SELECT u.id, u.username, u.avatar, u.bio, u.location, u.is_verified, u.member_level,
                   uf.created_at as follow_time
            FROM user_follows uf
            JOIN users u ON uf.user_id = u.id
            WHERE uf.following_id = %s
            ORDER BY uf.created_at DESC
            LIMIT %s OFFSET %s
        '''

        return self.db.query(query, (user_id, page_size, offset))

    def get_following(self, user_id, page=1, page_size=20):
        """获取关注列表"""
        offset = (page - 1) * page_size

        query = '''
            SELECT u.id, u.username, u.avatar, u.bio, u.location, u.is_verified, u.member_level,
                   uf.created_at as follow_time
            FROM user_follows uf
            JOIN users u ON uf.following_id = u.id
            WHERE uf.user_id = %s
            ORDER BY uf.created_at DESC
            LIMIT %s OFFSET %s
        '''

        return self.db.query(query, (user_id, page_size, offset))

    def get_notifications(self, user_id, page=1, page_size=20):
        """获取通知列表"""
        offset = (page - 1) * page_size

        return self.db.select(
            'notifications',
            where='user_id = %s',
            where_params=(user_id,),
            order_by='created_at DESC',
            limit=page_size,
            offset=offset
        )

    def get_notification(self, notification_id, user_id):
        """获取通知详情"""
        return self.db.select_one('notifications', where='id = %s AND user_id = %s', where_params=(notification_id, user_id))

    def mark_notification_read(self, notification_id):
        """标记通知为已读"""
        return self.db.update('notifications', {'is_read': 1}, where='id = %s', where_params=(notification_id,))

    def mark_all_notifications_read(self, user_id):
        """标记所有通知为已读"""
        return self.db.update('notifications', {'is_read': 1}, where='user_id = %s', where_params=(user_id,))

    def get_settings(self, user_id):
        """获取用户设置"""
        settings = self.db.select_one('user_settings', where='user_id = %s', where_params=(user_id,))

        if not settings:
            settings = {
                'privacy_level': 0,
                'notification_enabled': 1,
                'theme': 'light'
            }

        return settings

    def update_settings(self, user_id, update_data):
        """更新用户设置"""
        existing_settings = self.db.select_one('user_settings', where='user_id = %s', where_params=(user_id,))

        if existing_settings:
            return self.db.update('user_settings', update_data, where='user_id = %s', where_params=(user_id,))
        else:
            update_data['user_id'] = user_id
            return self.db.insert('user_settings', update_data)

    def search_users(self, keyword, page=1, page_size=20):
        """搜索用户"""
        offset = (page - 1) * page_size

        query = '''
            SELECT id, username, avatar, bio, location
            FROM users
            WHERE username LIKE %s OR bio LIKE %s
            ORDER BY id DESC
            LIMIT %s OFFSET %s
        '''

        search_pattern = f'%{keyword}%'

        return self.db.query(query, (search_pattern, search_pattern, page_size, offset))
