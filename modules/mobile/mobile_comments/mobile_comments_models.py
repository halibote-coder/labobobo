"""
移动端评论模块数据模型
"""
from config.database import BaseMySql
import datetime


class MobileCommentsModel:
    """移动端评论数据模型"""

    def __init__(self):
        self.db = BaseMySql()

    def get_comment_count(self, user_id):
        """获取评论数量"""
        result = self.db.select_one(
            'SELECT COUNT(*) as count FROM mood_comments WHERE user_id = %s',
            params=(user_id,)
        )
        return result['count'] if result else 0

    def get_user_comments(self, user_id, limit=20, offset=0):
        """获取用户评论"""
        comments = self.db.select(
            '''SELECT mc.*, m.content as mood_content, u.username as mood_username, u.is_verified, u.member_level
               FROM mood_comments mc 
               LEFT JOIN mood m ON mc.mood_id = m.id 
               LEFT JOIN users u ON m.user_id = u.id
               WHERE mc.user_id = %s 
               ORDER BY mc.created_at DESC 
               LIMIT %s OFFSET %s''',
            params=(user_id, limit, offset)
        )
        for comment in comments:
            if comment.get('created_at') and hasattr(comment['created_at'], 'strftime'):
                comment['created_at'] = comment['created_at'].strftime('%Y-%m-%d %H:%M:%S')
        return comments

    def delete_comment(self, comment_id, user_id):
        """删除评论"""
        comment = self.db.select_one('mood_comments', where='id = %s', where_params=(comment_id,))
        if comment:
            mood_id = comment['mood_id']
            result = self.db.delete_one(
                'mood_comments',
                where='id = %s AND user_id = %s',
                where_params=(comment_id, user_id)
            )
            if result:
                self.db.increment('mood', 'comments', where='id = %s', where_params=(mood_id,), decrement=True)
            return result
        return False

    def add_comment(self, user_id, mood_id, content):
        """添加评论"""
        comment_data = {
            'user_id': user_id,
            'mood_id': mood_id,
            'content': content
        }
        comment_id = self.db.insert('mood_comments', comment_data)
        if comment_id:
            self.db.increment('mood', 'comments', where='id = %s', where_params=(mood_id,))
        return comment_id
