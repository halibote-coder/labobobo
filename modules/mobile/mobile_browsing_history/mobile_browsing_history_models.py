"""
移动端浏览历史模块数据模型
"""
from config.database import BaseMySql


class MobileBrowsingHistoryModel:
    """移动端浏览历史数据模型"""

    def __init__(self):
        self.db = BaseMySql()

    def get_browsing_history_count(self, user_id):
        """获取浏览历史数量"""
        result = self.db.select_one(
            'SELECT COUNT(*) as count FROM browsing_history WHERE user_id = %s',
            params=(user_id,)
        )
        return result['count'] if result else 0

    def get_user_browsing_history(self, user_id, limit=20, offset=0):
        """获取用户浏览历史"""
        history = self.db.select(
            '''SELECT bh.*, m.content as mood_content, u.username as mood_username, u.is_verified, u.member_level
               FROM browsing_history bh 
               LEFT JOIN moods m ON bh.mood_id = m.id 
               LEFT JOIN users u ON m.user_id = u.id
               WHERE bh.user_id = %s 
               ORDER BY bh.created_at DESC 
               LIMIT %s OFFSET %s''',
            params=(user_id, limit, offset)
        )
        return history

    def delete_browsing_history(self, history_id, user_id):
        """删除浏览历史"""
        return self.db.delete_one(
            'browsing_history',
            where='id = %s AND user_id = %s',
            where_params=(history_id, user_id)
        )

    def clear_browsing_history(self, user_id):
        """清空浏览历史"""
        return self.db.delete(
            'browsing_history',
            where='user_id = %s',
            where_params=(user_id,)
        )

    def add_browsing_history(self, user_id, mood_id):
        """添加浏览历史"""
        history_data = {
            'user_id': user_id,
            'mood_id': mood_id
        }
        return self.db.insert('browsing_history', history_data, ignore_duplicate=True)
