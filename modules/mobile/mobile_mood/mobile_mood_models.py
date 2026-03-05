"""
移动端动态模块数据模型
"""
from config.database import BaseMySql


class MobileMoodModel:
    """移动端动态数据模型"""

    def __init__(self):
        self.db = BaseMySql()

    def get_moods(self, page_size, offset):
        """获取动态列表"""
        return self.db.select_join(
            table='mood m',
            joins=[{'table': 'users u', 'on': 'm.user_id = u.id', 'type': 'INNER'}],
            fields='m.*, u.username, u.avatar, u.email_verified as is_verified, u.member_level',
            order_by='m.created_at DESC',
            limit=page_size,
            offset=offset
        )

    def get_moods_count(self):
        """获取动态数量"""
        return self.db.count('mood')

    def get_mood(self, mood_id):
        """获取动态详情"""
        return self.db.select_join_one(
            table='mood m',
            joins=[{'table': 'users u', 'on': 'm.user_id = u.id', 'type': 'INNER'}],
            fields='m.*, u.username, u.avatar, u.email_verified as is_verified, u.member_level',
            where='m.id = %s',
            where_params=(mood_id,)
        )

    def get_user_moods(self, user_id, page_size, offset):
        """获取用户动态"""
        return self.db.select_join(
            table='mood m',
            joins=[{'table': 'users u', 'on': 'm.user_id = u.id', 'type': 'INNER'}],
            fields='m.*, u.username, u.avatar, u.email_verified as is_verified, u.member_level',
            where='m.user_id = %s',
            where_params=(user_id,),
            order_by='m.created_at DESC',
            limit=page_size,
            offset=offset
        )

    def get_user_moods_count(self, user_id):
        """获取用户动态数量"""
        return self.db.count('mood', where='user_id = %s', where_params=(user_id,))

    def create_mood(self, mood_data):
        """创建动态"""
        return self.db.insert('mood', mood_data)

    def update_mood(self, mood_id, user_id, update_data):
        """更新动态"""
        return self.db.update('mood', update_data, where='id = %s AND user_id = %s', where_params=(mood_id, user_id))

    def delete_mood(self, mood_id, user_id):
        """删除动态"""
        return self.db.delete_one('mood', where='id = %s AND user_id = %s', where_params=(mood_id, user_id))

    def like_mood(self, mood_id, user_id):
        """点赞动态"""
        return self.db.insert('mood_likes', {'mood_id': mood_id, 'user_id': user_id})

    def unlike_mood(self, mood_id, user_id):
        """取消点赞"""
        return self.db.delete_one('mood_likes', where='mood_id = %s AND user_id = %s', where_params=(mood_id, user_id))

    def check_like(self, mood_id, user_id):
        """检查是否点赞"""
        return self.db.select_one('mood_likes', where='mood_id = %s AND user_id = %s', where_params=(mood_id, user_id))

    def get_likes_count(self, mood_id):
        """获取点赞数"""
        return self.db.count('mood_likes', where='mood_id = %s', where_params=(mood_id,))

    def get_comments(self, mood_id, page_size=10, offset=0):
        """获取评论列表"""
        return self.db.select_join(
            table='mood_comments mc',
            joins=[{'table': 'users u', 'on': 'mc.user_id = u.id', 'type': 'LEFT'}],
            fields='mc.*, u.username, u.avatar, u.is_verified, u.member_level',
            where='mc.mood_id = %s',
            where_params=(mood_id,),
            order_by='mc.created_at DESC',
            limit=page_size,
            offset=offset
        )

    def get_comments_count(self, mood_id):
        """获取评论数"""
        return self.db.count('mood_comments', where='mood_id = %s', where_params=(mood_id,))

    def add_comment(self, comment_data):
        """添加评论"""
        return self.db.insert('mood_comments', comment_data)

    def delete_comment(self, comment_id, user_id):
        """删除评论"""
        return self.db.delete_one('mood_comments', where='id = %s AND user_id = %s', where_params=(comment_id, user_id))

    def like_comment(self, comment_id, user_id):
        """点赞评论"""
        return self.db.insert('mood_comment_likes', {'comment_id': comment_id, 'user_id': user_id})

    def unlike_comment(self, comment_id, user_id):
        """取消点赞评论"""
        return self.db.delete_one('mood_comment_likes', where='comment_id = %s AND user_id = %s', where_params=(comment_id, user_id))

    def check_comment_like(self, comment_id, user_id):
        """检查是否点赞评论"""
        return self.db.select_one('mood_comment_likes', where='comment_id = %s AND user_id = %s', where_params=(comment_id, user_id))

    def get_comment_likes_count(self, comment_id):
        """获取评论点赞数"""
        return self.db.count('mood_comment_likes', where='comment_id = %s', where_params=(comment_id,))

    def increment_comments(self, mood_id):
        """增加评论数"""
        return self.db.increment('mood', 'comments', where='id = %s', where_params=(mood_id,))

    def decrement_comments(self, mood_id):
        """减少评论数"""
        return self.db.increment('mood', 'comments', where='id = %s', where_params=(mood_id,), decrement=True)

    def increment_views(self, mood_id):
        """增加浏览数"""
        return self.db.increment('mood', 'views', where='id = %s', where_params=(mood_id,))
