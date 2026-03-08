"""
机器人用户数据模型
"""
from config.database import BaseMySql


class RobotUsersModel:
    """机器人用户数据模型"""

    def __init__(self):
        self.db = BaseMySql()

    def get_robot_config(self, robot_id):
        """获取机器人配置"""
        return self.db.select_one(
            'robot_users_config',
            where='robot_id = %s',
            where_params=(robot_id,)
        )

    def get_all_active_robots(self):
        """获取所有活跃的机器人"""
        query = '''
            SELECT ruc.*, u.username, u.email, u.avatar
            FROM robot_users_config ruc
            JOIN users u ON ruc.robot_id = u.id
            WHERE ruc.status = %s
            ORDER BY ruc.id
        '''
        return self.db.query(query, ('active',))

    def create_robot_config(self, robot_data):
        """创建机器人配置"""
        return self.db.insert('robot_users_config', robot_data)

    def update_robot_config(self, robot_id, update_data):
        """更新机器人配置"""
        return self.db.update(
            'robot_users_config',
            update_data,
            where='robot_id = %s',
            where_params=(robot_id,)
        )

    def update_last_post_time(self, robot_id):
        """更新最后发动态时间"""
        return self.db.update(
            'robot_users_config',
            {'last_post_time': None},
            where='robot_id = %s',
            where_params=(robot_id,)
        )

    def update_last_like_time(self, robot_id):
        """更新最后点赞时间"""
        return self.db.update(
            'robot_users_config',
            {'last_like_time': None},
            where='robot_id = %s',
            where_params=(robot_id,)
        )

    def update_last_comment_time(self, robot_id):
        """更新最后评论时间"""
        return self.db.update(
            'robot_users_config',
            {'last_comment_time': None},
            where='robot_id = %s',
            where_params=(robot_id,)
        )

    def update_last_follow_time(self, robot_id):
        """更新最后关注时间"""
        return self.db.update(
            'robot_users_config',
            {'last_follow_time': None},
            where='robot_id = %s',
            where_params=(robot_id,)
        )

    def update_last_friend_action_time(self, robot_id):
        """更新最后好友操作时间"""
        return self.db.update(
            'robot_users_config',
            {'last_friend_action_time': None},
            where='robot_id = %s',
            where_params=(robot_id,)
        )

    def log_activity(self, robot_id, activity_type, target_id=None, content=None, status='success', error_message=None):
        """记录机器人活动"""
        log_data = {
            'robot_id': robot_id,
            'activity_type': activity_type,
            'target_id': target_id,
            'content': content,
            'status': status,
            'error_message': error_message
        }
        return self.db.insert('robot_activity_log', log_data)

    def get_daily_stats(self, robot_id, stat_date):
        """获取每日统计"""
        return self.db.select_one(
            'robot_daily_stats',
            where='robot_id = %s AND stat_date = %s',
            where_params=(robot_id, stat_date)
        )

    def create_or_update_daily_stats(self, robot_id, stat_date, stats_data):
        """创建或更新每日统计"""
        existing = self.get_daily_stats(robot_id, stat_date)
        if existing:
            return self.db.update(
                'robot_daily_stats',
                stats_data,
                where='robot_id = %s AND stat_date = %s',
                where_params=(robot_id, stat_date)
            )
        else:
            stats_data['robot_id'] = robot_id
            stats_data['stat_date'] = stat_date
            return self.db.insert('robot_daily_stats', stats_data)

    def increment_daily_stat(self, robot_id, stat_date, stat_field, increment=1):
        """增加每日统计"""
        existing = self.get_daily_stats(robot_id, stat_date)
        if existing:
            return self.db.increment(
                'robot_daily_stats',
                stat_field,
                where='robot_id = %s AND stat_date = %s',
                where_params=(robot_id, stat_date),
                step=increment
            )
        else:
            stats_data = {
                'robot_id': robot_id,
                'stat_date': stat_date
            }
            stats_data[stat_field] = increment
            return self.db.insert('robot_daily_stats', stats_data)

    def delete_daily_stats(self, robot_id, stat_date):
        """删除每日统计（用于每日重置）"""
        return self.db.delete(
            'robot_daily_stats',
            where='robot_id = %s AND stat_date = %s',
            where_params=(robot_id, stat_date)
        )

    def get_recent_activities(self, robot_id, limit=10):
        """获取最近的活动记录"""
        return self.db.select(
            'robot_activity_log',
            where='robot_id = %s',
            where_params=(robot_id,),
            order_by='created_at DESC',
            limit=limit
        )

    def get_robot_friends(self, robot_user_id):
        """获取机器人的好友列表"""
        query = '''
            SELECT u.id, u.username, u.avatar
            FROM user_friends uf
            JOIN users u ON (uf.user_id = u.id OR uf.friend_id = u.id)
            WHERE (uf.user_id = %s OR uf.friend_id = %s) 
            AND uf.status = %s
            AND u.id != %s
        '''
        return self.db.query(query, (robot_user_id, robot_user_id, 'accepted', robot_user_id))

    def get_non_friend_robots(self, robot_user_id, robot_ids):
        """获取不是好友的机器人用户"""
        if not robot_ids:
            return []
        
        placeholders = ','.join(['%s'] * len(robot_ids))
        query = f'''
            SELECT u.id, u.username, u.avatar
            FROM users u
            WHERE u.id IN ({placeholders})
            AND u.id != %s
            AND NOT EXISTS (
                SELECT 1 FROM user_friends uf
                WHERE (uf.user_id = %s AND uf.friend_id = u.id)
                OR (uf.friend_id = %s AND uf.user_id = u.id)
            )
        '''
        params = robot_ids + [robot_user_id, robot_user_id, robot_user_id]
        return self.db.query(query, params)

    def update_emotional_state(self, robot_id, new_state):
        """更新机器人的情绪状态"""
        return self.db.update(
            'robot_users_config',
            {'emotional_state': new_state},
            where='robot_id = %s',
            where_params=(robot_id,)
        )

    def update_robot_status(self, robot_id, status):
        """更新机器人的状态"""
        return self.db.update(
            'robot_users_config',
            {'status': status},
            where='robot_id = %s',
            where_params=(robot_id,)
        )
