"""
统一的机器人学习服务
整合所有学习、记忆、反馈等功能到robot_learning表
"""

import json
from datetime import datetime, timedelta
from config.database import BaseMySql


class RobotLearningService:
    """统一的机器人学习服务类"""
    
    def __init__(self):
        self.db = BaseMySql()
    
    def add_learning(self, robot_id, learning_type, content, source_type='memory', 
                   source_id=None, target_id=None, emotion='neutral', 
                   themes=None, importance=5, learning_weight=1.0):
        """添加学习记录"""
        learning_data = {
            'robot_id': robot_id,
            'learning_type': learning_type,
            'content': content,
            'content_summary': self._generate_summary(content),
            'source_type': source_type,
            'source_id': source_id,
            'target_id': target_id,
            'emotion': emotion,
            'themes': themes,
            'importance': importance,
            'learning_weight': learning_weight,
            'usage_count': 0,
            'recall_count': 0,
            'success_count': 0,
            'failure_count': 0,
            'adaptation_count': 0,
            'created_at': datetime.now()
        }
        
        learning_id = self.db.insert('robot_learning', learning_data)
        return learning_id
    
    def get_learnings(self, robot_id, learning_type=None, source_type=None, 
                    emotion=None, limit=10, order_by='importance DESC, created_at DESC'):
        """获取学习记录"""
        where_clause = 'robot_id = %s'
        where_params = [robot_id]
        
        if learning_type:
            where_clause += ' AND learning_type = %s'
            where_params.append(learning_type)
        
        if source_type:
            where_clause += ' AND source_type = %s'
            where_params.append(source_type)
        
        if emotion:
            where_clause += ' AND emotion = %s'
            where_params.append(emotion)
        
        learnings = self.db.query(
            f'SELECT * FROM robot_learning WHERE {where_clause} ORDER BY {order_by} LIMIT %s',
            where_params + [limit]
        )
        
        return learnings
    
    def get_random_learning(self, robot_id, learning_type=None, emotion=None):
        """随机获取一条学习记录（排除自我反思类型）"""
        learnings = self.get_learnings(robot_id, learning_type, None, emotion, limit=20)
        
        if learnings:
            learning = learnings[0]
            
            # 更新使用次数
            self.db.update(
                'robot_learning',
                {
                    'usage_count': learning['usage_count'] + 1,
                    'last_used_at': datetime.now()
                },
                where='id = %s',
                where_params=(learning['id'],)
            )
            
            return learning
        
        return None
    
    def get_random_learning_for_post(self, robot_id, learning_type=None, emotion=None):
        """随机获取一条用于发布动态的学习记录（排除自我反思和评论类型）"""
        where_clause = 'robot_id = %s AND learning_type != %s AND learning_type != %s'
        where_params = [robot_id, 'self_reflection', 'comment']
        
        if learning_type:
            where_clause += ' AND learning_type = %s'
            where_params.append(learning_type)
        
        if emotion:
            where_clause += ' AND emotion = %s'
            where_params.append(emotion)
        
        learnings = self.db.query(
            f'SELECT * FROM robot_learning WHERE {where_clause} ORDER BY importance DESC, created_at DESC LIMIT 20',
            where_params
        )
        
        if learnings:
            learning = learnings[0]
            
            # 更新使用次数
            self.db.update(
                'robot_learning',
                {
                    'usage_count': learning['usage_count'] + 1,
                    'last_used_at': datetime.now()
                },
                where='id = %s',
                where_params=(learning['id'],)
            )
            
            return learning
        
        return None
    
    def recall_learnings(self, robot_id, learning_type=None, limit=10):
        """回忆学习记录"""
        learnings = self.get_learnings(robot_id, learning_type, limit=limit)
        
        # 更新回忆次数
        for learning in learnings:
            self.db.update(
                'robot_learning',
                {
                    'recall_count': learning['recall_count'] + 1,
                    'last_recalled_at': datetime.now()
                },
                where='id = %s',
                where_params=(learning['id'],)
            )
        
        return learnings
    
    def update_learning_importance(self, learning_id, importance):
        """更新学习记录的重要性"""
        return self.db.update(
            'robot_learning',
            {'importance': importance},
            where='id = %s',
            where_params=(learning_id,)
        )
    
    def update_learning_weight(self, learning_id, learning_weight):
        """更新学习记录的权重"""
        return self.db.update(
            'robot_learning',
            {'learning_weight': learning_weight},
            where='id = %s',
            where_params=(learning_id,)
        )
    
    def record_success(self, learning_id):
        """记录成功"""
        learning = self.db.select_one('robot_learning', where='id = %s', where_params=(learning_id,))
        
        if learning:
            return self.db.update(
                'robot_learning',
                {
                    'success_count': learning['success_count'] + 1,
                    'adaptation_count': learning['adaptation_count'] + 1
                },
                where='id = %s',
                where_params=(learning_id,)
            )
        
        return None
    
    def record_failure(self, learning_id):
        """记录失败"""
        learning = self.db.select_one('robot_learning', where='id = %s', where_params=(learning_id,))
        
        if learning:
            return self.db.update(
                'robot_learning',
                {
                    'failure_count': learning['failure_count'] + 1,
                    'adaptation_count': learning['adaptation_count'] + 1
                },
                where='id = %s',
                where_params=(learning_id,)
            )
        
        return None
    
    def get_learnings_by_theme(self, robot_id, theme, limit=10):
        """按主题获取学习记录"""
        learnings = self.db.query(
            '''SELECT * FROM robot_learning 
            WHERE robot_id = %s AND themes LIKE %s 
            ORDER BY importance DESC, created_at DESC 
            LIMIT %s''',
            (robot_id, f'%{theme}%', limit)
        )
        
        return learnings
    
    def get_learnings_by_date_range(self, robot_id, start_date, end_date, limit=50, exclude_self_reflection=False, exclude_comment=False):
        """按日期范围获取学习记录"""
        where_clause = '''WHERE robot_id = %s 
        AND created_at >= %s AND created_at <= %s'''
        where_params = [robot_id, start_date, end_date]
        
        if exclude_self_reflection:
            where_clause += ' AND learning_type != %s'
            where_params.append('self_reflection')
        
        if exclude_comment:
            where_clause += ' AND learning_type != %s'
            where_params.append('comment')
        
        query = f'''SELECT * FROM robot_learning 
        {where_clause} 
        ORDER BY created_at DESC 
        LIMIT %s'''
        where_params.append(limit)
        
        learnings = self.db.query(query, where_params)
        
        return learnings
    
    def get_learning_statistics(self, robot_id, days=30):
        """获取学习统计信息"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        learnings = self.get_learnings_by_date_range(robot_id, start_date, end_date, limit=1000)
        
        # 统计学习类型
        learning_type_counts = {}
        # 统计来源类型
        source_type_counts = {}
        # 统计情感
        emotion_counts = {}
        # 统计主题
        theme_counts = {}
        
        total_success = 0
        total_failure = 0
        total_adaptation = 0
        
        for learning in learnings:
            # 学习类型统计
            l_type = learning['learning_type']
            learning_type_counts[l_type] = learning_type_counts.get(l_type, 0) + 1
            
            # 来源类型统计
            s_type = learning['source_type']
            source_type_counts[s_type] = source_type_counts.get(s_type, 0) + 1
            
            # 情感统计
            emotion = learning['emotion']
            emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
            
            # 主题统计
            if learning['themes']:
                for theme in learning['themes'].split(','):
                    theme = theme.strip()
                    if theme:
                        theme_counts[theme] = theme_counts.get(theme, 0) + 1
            
            # 成功失败统计
            total_success += learning['success_count']
            total_failure += learning['failure_count']
            total_adaptation += learning['adaptation_count']
        
        return {
            'total_learnings': len(learnings),
            'learning_type_counts': learning_type_counts,
            'source_type_counts': source_type_counts,
            'emotion_counts': emotion_counts,
            'theme_counts': theme_counts,
            'total_success': total_success,
            'total_failure': total_failure,
            'total_adaptation': total_adaptation,
            'success_rate': total_success / (total_success + total_failure) if (total_success + total_failure) > 0 else 0
        }
    
    def get_high_importance_learnings(self, robot_id, limit=10):
        """获取高重要性的学习记录"""
        learnings = self.db.query(
            '''SELECT * FROM robot_learning 
            WHERE robot_id = %s AND importance >= 7 
            ORDER BY importance DESC, created_at DESC 
            LIMIT %s''',
            (robot_id, limit)
        )
        
        return learnings
    
    def get_frequently_used_learnings(self, robot_id, limit=10):
        """获取频繁使用的学习记录"""
        learnings = self.db.query(
            '''SELECT * FROM robot_learning 
            WHERE robot_id = %s AND usage_count > 0 
            ORDER BY usage_count DESC, last_used_at DESC 
            LIMIT %s''',
            (robot_id, limit)
        )
        
        return learnings
    
    def get_recent_learnings(self, robot_id, limit=10):
        """获取最近的学习记录"""
        learnings = self.db.query(
            '''SELECT * FROM robot_learning 
            WHERE robot_id = %s 
            ORDER BY created_at DESC 
            LIMIT %s''',
            (robot_id, limit)
        )
        
        return learnings
    
    def analyze_learning_patterns(self, robot_id, days=30):
        """分析学习模式"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        learnings = self.get_learnings_by_date_range(robot_id, start_date, end_date, limit=1000)
        
        # 分析学习类型趋势
        learning_type_trend = {}
        # 分析情感趋势
        emotion_trend = {}
        # 分析主题趋势
        theme_trend = {}
        
        for learning in learnings:
            created_date = learning['created_at'].date()
            
            # 学习类型趋势
            l_type = learning['learning_type']
            if l_type not in learning_type_trend:
                learning_type_trend[l_type] = []
            learning_type_trend[l_type].append(created_date)
            
            # 情感趋势
            emotion = learning['emotion']
            if emotion not in emotion_trend:
                emotion_trend[emotion] = []
            emotion_trend[emotion].append(created_date)
            
            # 主题趋势
            if learning['themes']:
                for theme in learning['themes'].split(','):
                    theme = theme.strip()
                    if theme:
                        if theme not in theme_trend:
                            theme_trend[theme] = []
                        theme_trend[theme].append(created_date)
        
        return {
            'learning_type_trend': learning_type_trend,
            'emotion_trend': emotion_trend,
            'theme_trend': theme_trend
        }
    
    def cleanup_old_learnings(self, robot_id, days=90):
        """清理旧的学习记录"""
        cutoff_date = datetime.now() - timedelta(days=days)
        
        # 只清理低重要性且很少使用的学习记录
        deleted_count = self.db.query(
            '''DELETE FROM robot_learning 
            WHERE robot_id = %s 
            AND created_at < %s 
            AND importance < 5 
            AND usage_count < 3 
            AND recall_count < 3''',
            (robot_id, cutoff_date)
        )
        
        return deleted_count
    
    def _generate_summary(self, content):
        """生成内容摘要"""
        if not content:
            return ''
        
        # 如果是JSON，提取关键信息
        if content.startswith('{'):
            try:
                content_dict = json.loads(content)
                if isinstance(content_dict, dict):
                    # 提取学习要点
                    learning_points = content_dict.get('learning_points', [])
                    if learning_points:
                        return learning_points[0][:100]
                    
                    # 提取见解
                    insights = content_dict.get('insights', [])
                    if insights:
                        return insights[0][:100]
                    
                    # 提取内容
                    content_text = content_dict.get('content', str(content_dict))
                    return content_text[:100]
            except json.JSONDecodeError:
                pass
        
        # 如果是普通文本，截取前100个字符
        return str(content)[:100]
    
    def extract_themes_from_content(self, content):
        """从内容中提取主题"""
        theme_keywords = {
            'work': ['工作', '项目', '任务', '同事', '会议', '加班', '职业', '专业'],
            'life': ['生活', '日常', '吃饭', '睡觉', '休息', '散步', '生活'],
            'learning': ['学习', '读书', '课程', '知识', '技能', '提升', '成长'],
            'social': ['朋友', '聚会', '交流', '聊天', '社交', '活动'],
            'thinking': ['思考', '感悟', '想法', '观点', '看法', '思考'],
            'emotion': ['心情', '情绪', '感受', '感觉', '心情', '情绪'],
            'growth': ['成长', '进步', '提升', '发展', '改变', '成长'],
            'wisdom': ['智慧', '明白', '懂得', '领悟', '体会', '智慧']
        }
        
        themes = []
        content_lower = content.lower()
        
        for theme, keywords in theme_keywords.items():
            if any(keyword in content_lower for keyword in keywords):
                themes.append(theme)
        
        return ','.join(themes) if themes else None
