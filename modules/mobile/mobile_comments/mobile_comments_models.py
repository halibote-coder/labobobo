"""
移动端评论模块数据模型
"""
from config.database import BaseMySql


class MobileCommentsModel:
    """移动端评论数据模型"""

    def __init__(self):
        self.db = BaseMySql()

    def get_comment_count(self, user_id):
        """获取评论数量"""
        result = self.db.select_one(
            'SELECT COUNT(*) as count FROM comments WHERE user_id = %s',
            params=(user_id,)
        )
        return result['count'] if result else 0

    def get_user_comments(self, user_id, limit=20, offset=0):
        """获取用户评论"""
        comments = self.db.select(
            '''SELECT c.*, m.content as mood_content, u.username as mood_username
               FROM comments c 
               LEFT JOIN moods m ON c.mood_id = m.id 
               LEFT JOIN users u ON m.user_id = u.id
               WHERE c.user_id = %s 
               ORDER BY c.created_at DESC 
               LIMIT %s OFFSET %s''',
            params=(user_id, limit, offset)
        )
        return comments

    def delete_comment(self, comment_id, user_id):
        """删除评论"""
        return self.db.delete_one(
            'comments',
            where='id = %s AND user_id = %s',
            where_params=(comment_id, user_id)
        )

    def add_comment(self, user_id, mood_id, content):
        """添加评论"""
        comment_data = {
            'user_id': user_id,
            'mood_id': mood_id,
            'content': content
        }
        return self.db.insert('comments', comment_data)
