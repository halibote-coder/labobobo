"""
移动端全部服务模块数据模型
"""
from config.database import BaseMySql


class MobileServicesModel:
    """移动端全部服务数据模型"""

    def __init__(self):
        self.db = BaseMySql()
        self._table_cache = {}

    def table_exists(self, table_name):
        """检测表是否存在"""
        if table_name in self._table_cache:
            return self._table_cache[table_name]
        
        result = self.db.select_one(
            "SELECT COUNT(*) as count FROM information_schema.tables WHERE table_schema = DATABASE() AND table_name = %s",
            params=(table_name,)
        )
        exists = result and result.get('count', 0) > 0
        self._table_cache[table_name] = exists
        return exists

    def get_message_count(self, user_id):
        """获取消息数量"""
        if not self.table_exists('messages'):
            return 0
        result = self.db.select_one(
            'SELECT COUNT(*) as count FROM messages WHERE receiver_id = %s AND is_read = 0',
            params=(user_id,)
        )
        return result['count'] if result else 0

    def get_favorite_count(self, user_id):
        """获取收藏数量"""
        if not self.table_exists('favorites'):
            return 0
        result = self.db.select_one(
            'SELECT COUNT(*) as count FROM favorites WHERE user_id = %s',
            params=(user_id,)
        )
        return result['count'] if result else 0

    def get_comment_count(self, user_id):
        """获取评论数量"""
        if not self.table_exists('comments'):
            return 0
        result = self.db.select_one(
            'SELECT COUNT(*) as count FROM comments WHERE user_id = %s',
            params=(user_id,)
        )
        return result['count'] if result else 0

    def get_browsing_history_count(self, user_id):
        """获取浏览历史数量"""
        if not self.table_exists('browsing_history'):
            return 0
        result = self.db.select_one(
            'SELECT COUNT(*) as count FROM browsing_history WHERE user_id = %s',
            params=(user_id,)
        )
        return result['count'] if result else 0

    def get_badge_count(self, user_id):
        """获取徽章数量"""
        if not self.table_exists('user_badges'):
            return 0
        result = self.db.select_one(
            'SELECT COUNT(*) as count FROM user_badges WHERE user_id = %s',
            params=(user_id,)
        )
        return result['count'] if result else 0

    def get_achievement_points(self, user_id):
        """获取成就分"""
        result = self.db.select_one(
            'SELECT achievement_points FROM users WHERE id = %s',
            params=(user_id,)
        )
        return result['achievement_points'] if result and result.get('achievement_points') else 0

    def get_user_badges(self, user_id, limit=10, offset=0):
        """获取用户徽章列表"""
        if not self.table_exists('user_badges'):
            return []
        badges = self.db.select(
            '''SELECT ub.*, b.name, b.icon, b.description 
               FROM user_badges ub 
               LEFT JOIN badges b ON ub.badge_id = b.id 
               WHERE ub.user_id = %s 
               ORDER BY ub.created_at DESC 
               LIMIT %s OFFSET %s''',
            params=(user_id, limit, offset)
        )
        return badges

    def get_browsing_history(self, user_id, limit=20, offset=0):
        """获取浏览历史"""
        if not self.table_exists('browsing_history'):
            return []
        history = self.db.select(
            'SELECT * FROM browsing_history WHERE user_id = %s ORDER BY created_at DESC LIMIT %s OFFSET %s',
            params=(user_id, limit, offset)
        )
        return history

    def get_user_favorites(self, user_id, limit=20, offset=0):
        """获取用户收藏"""
        if not self.table_exists('favorites'):
            return []
        favorites = self.db.select(
            '''SELECT f.*, m.content, m.created_at as mood_created_at 
               FROM favorites f 
               LEFT JOIN moods m ON f.mood_id = m.id 
               WHERE f.user_id = %s 
               ORDER BY f.created_at DESC 
               LIMIT %s OFFSET %s''',
            params=(user_id, limit, offset)
        )
        return favorites

    def get_user_comments(self, user_id, limit=20, offset=0):
        """获取用户评论"""
        if not self.table_exists('comments'):
            return []
        comments = self.db.select(
            '''SELECT c.*, m.content as mood_content 
               FROM comments c 
               LEFT JOIN moods m ON c.mood_id = m.id 
               WHERE c.user_id = %s 
               ORDER BY c.created_at DESC 
               LIMIT %s OFFSET %s''',
            params=(user_id, limit, offset)
        )
        return comments

    def get_messages(self, user_id, limit=20, offset=0):
        """获取消息列表"""
        if not self.table_exists('messages'):
            return []
        messages = self.db.select(
            '''SELECT m.*, u.username, u.avatar 
               FROM messages m 
               LEFT JOIN users u ON m.sender_id = u.id 
               WHERE m.receiver_id = %s 
               ORDER BY m.created_at DESC 
               LIMIT %s OFFSET %s''',
            params=(user_id, limit, offset)
        )
        return messages

    def mark_message_as_read(self, message_id, user_id):
        """标记消息为已读"""
        if not self.table_exists('messages'):
            return False
        return self.db.update(
            'messages',
            {'is_read': 1},
            where='id = %s AND receiver_id = %s',
            where_params=(message_id, user_id)
        )

    def delete_browsing_history(self, history_id, user_id):
        """删除浏览历史"""
        if not self.table_exists('browsing_history'):
            return False
        return self.db.delete_one(
            'browsing_history',
            where='id = %s AND user_id = %s',
            where_params=(history_id, user_id)
        )

    def delete_favorite(self, favorite_id, user_id):
        """删除收藏"""
        if not self.table_exists('favorites'):
            return False
        return self.db.delete_one(
            'favorites',
            where='id = %s AND user_id = %s',
            where_params=(favorite_id, user_id)
        )

    def delete_comment(self, comment_id, user_id):
        """删除评论"""
        if not self.table_exists('comments'):
            return False
        return self.db.delete_one(
            'comments',
            where='id = %s AND user_id = %s',
            where_params=(comment_id, user_id)
        )

    def get_applications(self, limit=20, offset=0):
        """获取应用列表"""
        if not self.table_exists('applications'):
            return []
        apps = self.db.select(
            'SELECT * FROM applications WHERE status = 1 ORDER BY sort_order ASC, created_at DESC LIMIT %s OFFSET %s',
            params=(limit, offset)
        )
        return apps

    def get_games(self, limit=20, offset=0):
        """获取游戏列表"""
        if not self.table_exists('games'):
            return []
        games = self.db.select(
            'SELECT * FROM games WHERE status = 1 ORDER BY sort_order ASC, created_at DESC LIMIT %s OFFSET %s',
            params=(limit, offset)
        )
        return games

    def get_user_certification(self, user_id):
        """获取用户认证信息"""
        if not self.table_exists('user_certifications'):
            return None
        result = self.db.select_one(
            'SELECT * FROM user_certifications WHERE user_id = %s',
            params=(user_id,)
        )
        return result

    def get_available_tables(self):
        """获取可用的表列表"""
        tables = {
            'messages': self.table_exists('messages'),
            'favorites': self.table_exists('favorites'),
            'comments': self.table_exists('comments'),
            'browsing_history': self.table_exists('browsing_history'),
            'user_badges': self.table_exists('user_badges'),
            'badges': self.table_exists('badges'),
            'applications': self.table_exists('applications'),
            'games': self.table_exists('games'),
            'user_certifications': self.table_exists('user_certifications')
        }
        print(f"Available tables: {tables}")
        return tables
