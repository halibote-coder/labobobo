"""
机器人用户数据模型
"""
import datetime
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

    def get_all_active_robots_paginated(self, page=1, page_size=10):
        """获取所有活跃的机器人（分页）"""
        offset = (page - 1) * page_size
        query = '''
            SELECT ruc.*, u.username, u.email, u.avatar
            FROM robot_users_config ruc
            JOIN users u ON ruc.robot_id = u.id
            WHERE ruc.status = %s
            ORDER BY ruc.id
            LIMIT %s OFFSET %s
        '''
        robots = self.db.query(query, ('active', page_size, offset))
        
        count_query = '''
            SELECT COUNT(*) as total
            FROM robot_users_config ruc
            WHERE ruc.status = %s
        '''
        count_result = self.db.query(count_query, ('active',))
        total = count_result[0]['total'] if count_result else 0
        
        return {
            'robots': robots,
            'total': total,
            'page': page,
            'page_size': page_size,
            'total_pages': (total + page_size - 1) // page_size if page_size > 0 else 0
        }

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
            {'last_like_time': datetime.datetime.now()},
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

    def get_industry_experts(self):
        """获取所有行业专家机器人"""
        query = '''
            SELECT ruc.*, u.username, u.email, u.avatar
            FROM robot_users_config ruc
            JOIN users u ON ruc.robot_id = u.id
            WHERE ruc.status = %s AND ruc.is_industry_expert = %s
            ORDER BY ruc.id
        '''
        return self.db.query(query, ('active', 1))

    def get_experts_by_industry(self, industry_code):
        """根据行业获取专家列表"""
        query = '''
            SELECT ruc.*, u.username, u.email, u.avatar
            FROM robot_users_config ruc
            JOIN users u ON ruc.robot_id = u.id
            WHERE ruc.status = %s AND ruc.is_industry_expert = %s AND ruc.industry = %s
            ORDER BY ruc.id
        '''
        return self.db.query(query, ('active', 1, industry_code))

    def update_robot_as_expert(self, robot_id, expert_data):
        """将机器人设置为行业专家"""
        return self.db.update(
            'robot_users_config',
            expert_data,
            where='robot_id = %s',
            where_params=(robot_id,)
        )

    def update_last_news_fetch_time(self, robot_id):
        """更新最后获取资讯时间"""
        return self.db.update(
            'robot_users_config',
            {'last_news_fetch_time': None},
            where='robot_id = %s',
            where_params=(robot_id,)
        )

    def create_news(self, news_data):
        """创建资讯记录"""
        return self.db.insert('robot_industry_news', news_data)

    def get_pending_news(self, robot_id, limit=10):
        """获取待分析的资讯"""
        return self.db.select(
            'robot_industry_news',
            where='robot_id = %s AND status = %s',
            where_params=(robot_id, 'pending'),
            order_by='fetch_time DESC',
            limit=limit
        )

    def update_news_status(self, news_id, status):
        """更新资讯状态"""
        return self.db.update(
            'robot_industry_news',
            {'status': status},
            where='id = %s',
            where_params=(news_id,)
        )

    def get_news_by_id(self, news_id):
        """根据ID获取资讯"""
        return self.db.select_one(
            'robot_industry_news',
            where='id = %s',
            where_params=(news_id,)
        )

    def create_analysis(self, analysis_data):
        """创建分析记录"""
        return self.db.insert('robot_expert_analysis', analysis_data)

    def update_analysis(self, analysis_id, update_data):
        """更新分析记录"""
        return self.db.update(
            'robot_expert_analysis',
            update_data,
            where='id = %s',
            where_params=(analysis_id,)
        )

    def get_analysis_by_news_id(self, news_id):
        """根据资讯ID获取分析记录"""
        return self.db.select_one(
            'robot_expert_analysis',
            where='news_id = %s',
            where_params=(news_id,)
        )

    def get_recent_analyses(self, robot_id, limit=10):
        """获取最近的分析记录"""
        query = '''
            SELECT ea.*, inews.news_title
            FROM robot_expert_analysis ea
            JOIN robot_industry_news inews ON ea.news_id = inews.id
            WHERE ea.robot_id = %s
            ORDER BY ea.analysis_time DESC
            LIMIT %s
        '''
        return self.db.query(query, (robot_id, limit))

    def increment_news_fetched(self, robot_id, stat_date, increment=1):
        """增加获取资讯统计"""
        existing = self.get_daily_stats(robot_id, stat_date)
        if existing:
            return self.db.increment(
                'robot_daily_stats',
                'news_fetched',
                where='robot_id = %s AND stat_date = %s',
                where_params=(robot_id, stat_date),
                step=increment
            )
        else:
            stats_data = {
                'robot_id': robot_id,
                'stat_date': stat_date,
                'news_fetched': increment
            }
            return self.db.insert('robot_daily_stats', stats_data)

    def increment_news_analyzed(self, robot_id, stat_date, increment=1):
        """增加分析资讯统计"""
        existing = self.get_daily_stats(robot_id, stat_date)
        if existing:
            return self.db.increment(
                'robot_daily_stats',
                'news_analyzed',
                where='robot_id = %s AND stat_date = %s',
                where_params=(robot_id, stat_date),
                step=increment
            )
        else:
            stats_data = {
                'robot_id': robot_id,
                'stat_date': stat_date,
                'news_analyzed': increment
            }
            return self.db.insert('robot_daily_stats', stats_data)

    def get_all_industries(self):
        """获取所有行业分类"""
        return self.db.select(
            'robot_industry_categories',
            where='status = %s',
            where_params=('active',),
            order_by='sort_order ASC'
        )

    def get_industry_by_code(self, industry_code):
        """根据代码获取行业信息"""
        return self.db.select_one(
            'robot_industry_categories',
            where='industry_code = %s',
            where_params=(industry_code,)
        )

    def get_sub_industries(self, parent_id):
        """获取子行业"""
        return self.db.select(
            'robot_industry_categories',
            where='parent_id = %s AND status = %s',
            where_params=(parent_id, 'active'),
            order_by='sort_order ASC'
        )
