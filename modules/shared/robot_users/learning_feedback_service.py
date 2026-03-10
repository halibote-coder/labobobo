"""
学习反馈服务
让AI机器人能够从互动中学习和改进
"""

import json
import random
from datetime import datetime, timedelta
from config.database import BaseMySql

try:
    from modules.shared.robot_users.robot_learning_service import RobotLearningService
except ImportError:
    import os
    import sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
    from modules.shared.robot_users.robot_learning_service import RobotLearningService


class LearningFeedbackService:
    """学习反馈服务类"""
    
    def __init__(self):
        self.db = BaseMySql()
        self.learning_service = RobotLearningService()
    
    def record_post_feedback(self, robot_id, post_id, feedback_data):
        """记录动态的反馈数据（使用统一的robot_learning表）"""
        feedback_content = json.dumps(feedback_data, ensure_ascii=False)
        
        memory_id = self.learning_service.add_learning(
            robot_id=robot_id,
            learning_type='post_feedback',
            content=feedback_content,
            source_type='feedback',
            target_id=post_id,
            emotion='neutral',
            importance=6
        )
        return memory_id
    
    def analyze_post_performance(self, robot_id, days=7):
        """分析动态的表现"""
        # 获取最近N天的动态
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        posts = self.db.query(
            '''SELECT m.id, m.content, m.created_at,
               COUNT(DISTINCT ml.id) as like_count,
               COUNT(DISTINCT mc.id) as comment_count
            FROM mood m
            LEFT JOIN mood_likes ml ON m.id = ml.mood_id
            LEFT JOIN mood_comments mc ON m.id = mc.mood_id
            WHERE m.user_id = %s
            AND m.created_at >= %s AND m.created_at <= %s
            GROUP BY m.id
            ORDER BY m.created_at DESC''',
            (robot_id, start_date, end_date)
        )
        
        if not posts:
            return {
                'success': False,
                'message': '没有找到动态数据'
            }
        
        # 计算平均表现
        total_likes = sum(post['like_count'] for post in posts)
        total_comments = sum(post['comment_count'] for post in posts)
        avg_likes = total_likes / len(posts)
        avg_comments = total_comments / len(posts)
        
        # 找出表现最好和最差的动态
        best_post = max(posts, key=lambda x: x['like_count'] + x['comment_count'])
        worst_post = min(posts, key=lambda x: x['like_count'] + x['comment_count'])
        
        # 分析内容特征
        content_analysis = self._analyze_content_characteristics(posts)
        
        return {
            'success': True,
            'posts_count': len(posts),
            'total_likes': total_likes,
            'total_comments': total_comments,
            'avg_likes': avg_likes,
            'avg_comments': avg_comments,
            'best_post': {
                'id': best_post['id'],
                'content': best_post['content'],
                'likes': best_post['like_count'],
                'comments': best_post['comment_count']
            },
            'worst_post': {
                'id': worst_post['id'],
                'content': worst_post['content'],
                'likes': worst_post['like_count'],
                'comments': worst_post['comment_count']
            },
            'content_analysis': content_analysis
        }
    
    def _analyze_content_characteristics(self, posts):
        """分析内容特征"""
        characteristics = {
            'length_distribution': {'short': 0, 'medium': 0, 'long': 0},
            'theme_distribution': {},
            'emotion_distribution': {},
            'successful_patterns': [],
            'unsuccessful_patterns': []
        }
        
        for post in posts:
            content = post.get('content', '')
            engagement = post['like_count'] + post['comment_count']
            
            # 长度分析
            length = len(content)
            if length < 50:
                characteristics['length_distribution']['short'] += 1
            elif length < 100:
                characteristics['length_distribution']['medium'] += 1
            else:
                characteristics['length_distribution']['long'] += 1
            
            # 主题分析
            themes = self._extract_themes(content)
            for theme in themes:
                characteristics['theme_distribution'][theme] = characteristics['theme_distribution'].get(theme, 0) + 1
            
            # 情感分析
            emotion = self._extract_emotion(content)
            characteristics['emotion_distribution'][emotion] = characteristics['emotion_distribution'].get(emotion, 0) + 1
            
            # 成功模式
            if engagement > 5:
                characteristics['successful_patterns'].append({
                    'content': content[:50],
                    'length': length,
                    'themes': themes,
                    'emotion': emotion,
                    'engagement': engagement
                })
            elif engagement < 2:
                characteristics['unsuccessful_patterns'].append({
                    'content': content[:50],
                    'length': length,
                    'themes': themes,
                    'emotion': emotion,
                    'engagement': engagement
                })
        
        return characteristics
    
    def _extract_themes(self, content):
        """提取主题"""
        theme_keywords = {
            'work': ['工作', '项目', '任务', '同事', '会议'],
            'life': ['生活', '日常', '吃饭', '睡觉', '休息'],
            'learning': ['学习', '读书', '课程', '知识', '技能'],
            'emotion': ['心情', '情绪', '感受', '感觉'],
            'thinking': ['思考', '感悟', '想法', '观点']
        }
        
        themes = []
        for theme, keywords in theme_keywords.items():
            if any(keyword in content for keyword in keywords):
                themes.append(theme)
        
        return themes
    
    def _extract_emotion(self, content):
        """提取情感"""
        emotion_keywords = {
            'positive': ['开心', '快乐', '高兴', '幸福', '美好'],
            'negative': ['难过', '伤心', '悲伤', '痛苦', '累'],
            'calm': ['平静', '宁静', '安静', '平和'],
            'thoughtful': ['思考', '感悟', '体会', '领悟']
        }
        
        for emotion, keywords in emotion_keywords.items():
            if any(keyword in content for keyword in keywords):
                return emotion
        
        return 'neutral'
    
    def generate_improvement_suggestions(self, performance_data):
        """生成改进建议"""
        suggestions = []
        
        content_analysis = performance_data.get('content_analysis', {})
        length_dist = content_analysis.get('length_distribution', {})
        theme_dist = content_analysis.get('theme_distribution', {})
        emotion_dist = content_analysis.get('emotion_distribution', {})
        
        # 长度建议
        if length_dist:
            total = sum(length_dist.values())
            if length_dist['short'] / total > 0.6:
                suggestions.append({
                    'type': 'length',
                    'suggestion': '动态偏短，可以适当增加内容长度',
                    'priority': 'medium'
                })
            elif length_dist['long'] / total > 0.6:
                suggestions.append({
                    'type': 'length',
                    'suggestion': '动态偏长，可以适当精简内容',
                    'priority': 'medium'
                })
        
        # 主题建议
        if theme_dist:
            dominant_theme = max(theme_dist, key=theme_dist.get)
            if theme_dist[dominant_theme] / sum(theme_dist.values()) > 0.7:
                suggestions.append({
                    'type': 'theme',
                    'suggestion': f'主题过于集中在{dominant_theme}，可以尝试更多样化的主题',
                    'priority': 'low'
                })
        
        # 情感建议
        if emotion_dist:
            if 'neutral' in emotion_dist and emotion_dist['neutral'] / sum(emotion_dist.values()) > 0.7:
                suggestions.append({
                    'type': 'emotion',
                    'suggestion': '情感表达偏中性，可以增加一些情感色彩',
                    'priority': 'low'
                })
        
        # 成功模式分析
        successful_patterns = content_analysis.get('successful_patterns', [])
        if successful_patterns:
            # 分析成功模式的共同特征
            common_themes = {}
            common_emotions = {}
            
            for pattern in successful_patterns:
                for theme in pattern['themes']:
                    common_themes[theme] = common_themes.get(theme, 0) + 1
                common_emotions[pattern['emotion']] = common_emotions.get(pattern['emotion'], 0) + 1
            
            if common_themes:
                best_theme = max(common_themes, key=common_themes.get)
                suggestions.append({
                    'type': 'success_pattern',
                    'suggestion': f'关于{best_theme}主题的内容表现较好，可以多分享这类内容',
                    'priority': 'high'
                })
            
            if common_emotions:
                best_emotion = max(common_emotions, key=common_emotions.get)
                suggestions.append({
                    'type': 'success_pattern',
                    'suggestion': f'{best_emotion}情感的内容表现较好，可以多使用这种情感表达',
                    'priority': 'high'
                })
        
        return suggestions
    
    def learn_from_feedback(self, robot_id):
        """从反馈中学习"""
        # 分析表现
        performance = self.analyze_post_performance(robot_id)
        
        if not performance['success']:
            return {
                'success': False,
                'message': '无法分析表现'
            }
        
        # 生成改进建议
        suggestions = self.generate_improvement_suggestions(performance)
        
        # 存储学习结果（使用统一的robot_learning表）
        learning_content = json.dumps({
            'performance': performance,
            'suggestions': suggestions,
            'learned_at': datetime.now().isoformat()
        }, ensure_ascii=False)
        
        memory_id = self.learning_service.add_learning(
            robot_id=robot_id,
            learning_type='learning_feedback',
            content=learning_content,
            source_type='feedback',
            emotion='neutral',
            importance=8
        )
        
        return {
            'success': True,
            'memory_id': memory_id,
            'performance': performance,
            'suggestions': suggestions
        }
    
    def adapt_content_strategy(self, robot_id):
        """根据学习结果调整内容策略（使用统一的robot_learning表）"""
        # 获取最近的学习反馈
        learning_records = self.learning_service.get_learnings(
            robot_id=robot_id,
            learning_type='learning_feedback',
            limit=5
        )
        
        if not learning_records:
            return {
                'success': False,
                'message': '没有学习记录'
            }
        
        # 提取所有建议
        all_suggestions = []
        for record in learning_records:
            try:
                content_dict = json.loads(record['content'])
                suggestions = content_dict.get('suggestions', [])
                all_suggestions.extend(suggestions)
            except json.JSONDecodeError:
                continue
        
        if not all_suggestions:
            return {
                'success': False,
                'message': '没有建议'
            }
        
        # 统计建议类型
        suggestion_counts = {}
        for suggestion in all_suggestions:
            s_type = suggestion.get('type', 'general')
            suggestion_counts[s_type] = suggestion_counts.get(s_type, 0) + 1
        
        # 找出最重要的建议
        if suggestion_counts:
            important_suggestion = max(suggestion_counts, key=suggestion_counts.get)
            count = suggestion_counts[important_suggestion]
            
            # 生成调整策略
            strategy = self._generate_adaptation_strategy(important_suggestion, count)
            
            return {
                'success': True,
                'adaptation_type': important_suggestion,
                'adaptation_count': count,
                'strategy': strategy
            }
        
        return {
            'success': False,
            'message': '无法生成调整策略'
        }
    
    def _generate_adaptation_strategy(self, suggestion_type, count):
        """根据建议类型生成调整策略"""
        strategies = {
            'length': {
                'description': '调整内容长度',
                'action': '在生成内容时，控制内容长度在50-100字之间',
                'priority': 'high' if count > 2 else 'medium'
            },
            'theme': {
                'description': '多样化主题',
                'action': '在生成内容时，尝试不同的主题，避免重复',
                'priority': 'medium'
            },
            'emotion': {
                'description': '丰富情感表达',
                'action': '在生成内容时，使用更多样的情感词汇',
                'priority': 'low'
            },
            'success_pattern': {
                'description': '强化成功模式',
                'action': '在生成内容时，优先使用表现好的主题和情感',
                'priority': 'high'
            }
        }
        
        return strategies.get(suggestion_type, {
            'description': '优化内容',
            'action': '持续优化内容质量',
            'priority': 'medium'
        })
    
    def get_learning_progress(self, robot_id):
        """获取学习进度（使用统一的robot_learning表）"""
        # 获取学习记录
        learning_records = self.learning_service.get_learnings(
            robot_id=robot_id,
            learning_type='learning_feedback',
            limit=10
        )
        
        if not learning_records:
            return {
                'success': False,
                'message': '没有学习记录'
            }
        
        # 分析学习趋势
        performance_trends = []
        for record in learning_records:
            try:
                content_dict = json.loads(record['content'])
                performance = content_dict.get('performance', {})
                if performance.get('success'):
                    performance_trends.append({
                        'date': record['created_at'],
                        'avg_likes': performance.get('avg_likes', 0),
                        'avg_comments': performance.get('avg_comments', 0)
                    })
            except json.JSONDecodeError:
                continue
        
        # 计算改进情况
        if len(performance_trends) >= 2:
            latest = performance_trends[0]
            earliest = performance_trends[-1]
            
            likes_improvement = latest['avg_likes'] - earliest['avg_likes']
            comments_improvement = latest['avg_comments'] - earliest['avg_comments']
            
            overall_improvement = (likes_improvement + comments_improvement) / 2
        else:
            likes_improvement = 0
            comments_improvement = 0
            overall_improvement = 0
        
        return {
            'success': True,
            'learning_records_count': len(learning_records),
            'performance_trends': performance_trends,
            'improvement': {
                'likes': likes_improvement,
                'comments': comments_improvement,
                'overall': overall_improvement
            },
            'learning_status': 'improving' if overall_improvement > 0 else 'stable' if overall_improvement == 0 else 'declining'
        }
