"""
移动端收藏模块数据模型
"""
from config.database import BaseMySql


class MobileFavoritesModel:
    """移动端收藏数据模型"""

    def __init__(self):
        self.db = BaseMySql()

    def get_favorite_count(self, user_id):
        """获取收藏数量"""
        result = self.db.select_one(
            'SELECT COUNT(*) as count FROM favorites WHERE user_id = %s',
            params=(user_id,)
        )
        return result['count'] if result else 0

    def get_user_favorites(self, user_id, limit=20, offset=0):
        """获取用户收藏"""
        favorites = self.db.select(
            '''SELECT f.*, m.content, m.created_at as mood_created_at, u.username as mood_username, u.is_verified, u.member_level
               FROM favorites f 
               LEFT JOIN moods m ON f.mood_id = m.id 
               LEFT JOIN users u ON m.user_id = u.id
               WHERE f.user_id = %s 
               ORDER BY f.created_at DESC 
               LIMIT %s OFFSET %s''',
            params=(user_id, limit, offset)
        )
        return favorites

    def delete_favorite(self, favorite_id, user_id):
        """删除收藏"""
        return self.db.delete_one(
            'favorites',
            where='id = %s AND user_id = %s',
            where_params=(favorite_id, user_id)
        )

    def add_favorite(self, user_id, mood_id):
        """添加收藏"""
        favorite_data = {
            'user_id': user_id,
            'mood_id': mood_id
        }
        return self.db.insert('favorites', favorite_data, ignore_duplicate=True)
