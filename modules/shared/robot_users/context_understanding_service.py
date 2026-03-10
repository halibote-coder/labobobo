"""
上下文理解服务
让AI机器人能够理解情境和上下文信息
"""

import json
import random
from datetime import datetime, timedelta
from config.database import BaseMySql


class ContextUnderstandingService:
    """上下文理解服务类"""
    
    def __init__(self):
        self.db = BaseMySql()
    
    def understand_context(self, robot_id, recent_activities=None, time_context=None):
        """理解当前上下文"""
        # 获取机器人最近的动态
        recent_posts = self.db.query(
            '''SELECT id, content, created_at 
            FROM mood 
            WHERE user_id = %s 
            ORDER BY created_at DESC 
            LIMIT 10''',
            (robot_id,)
        )
        
        # 获取机器人最近的评论
        recent_comments = self.db.query(
            '''SELECT mc.content, m.content as post_content, mc.created_at
            FROM mood_comments mc
            JOIN mood m ON mc.mood_id = m.id
            WHERE mc.user_id = %s
            ORDER BY mc.created_at DESC
            LIMIT 10''',
            (robot_id,)
        )
        
        # 分析时间上下文
        if not time_context:
            time_context = self._analyze_time_context()
        
        # 分析活动上下文
        activity_context = self._analyze_activity_context(recent_posts, recent_comments)
        
        # 分析情感上下文
        emotion_context = self._analyze_emotion_context(recent_posts, recent_comments)
        
        # 分析主题上下文
        theme_context = self._analyze_theme_context(recent_posts, recent_comments)
        
        # 综合上下文
        context = {
            'time_context': time_context,
            'activity_context': activity_context,
            'emotion_context': emotion_context,
            'theme_context': theme_context,
            'recent_posts_count': len(recent_posts),
            'recent_comments_count': len(recent_comments),
            'overall_situation': self._summarize_situation(
                time_context, activity_context, emotion_context, theme_context
            )
        }
        
        return context
    
    def _analyze_time_context(self):
        """分析时间上下文"""
        now = datetime.now()
        hour = now.hour
        day_of_week = now.weekday()
        
        # 时间段
        if 5 <= hour < 9:
            time_period = 'morning'
            time_desc = '早晨'
        elif 9 <= hour < 12:
            time_period = 'forenoon'
            time_desc = '上午'
        elif 12 <= hour < 14:
            time_period = 'noon'
            time_desc = '中午'
        elif 14 <= hour < 18:
            time_period = 'afternoon'
            time_desc = '下午'
        elif 18 <= hour < 22:
            time_period = 'evening'
            time_desc = '晚上'
        else:
            time_period = 'night'
            time_desc = '深夜'
        
        # 星期
        weekdays = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
        weekday_desc = weekdays[day_of_week]
        
        # 是否工作日
        is_workday = day_of_week < 5
        
        # 是否周末
        is_weekend = not is_workday
        
        return {
            'time_period': time_period,
            'time_desc': time_desc,
            'hour': hour,
            'weekday': day_of_week,
            'weekday_desc': weekday_desc,
            'is_workday': is_workday,
            'is_weekend': is_weekend,
            'suggestion': self._get_time_suggestion(time_period, is_workday)
        }
    
    def _get_time_suggestion(self, time_period, is_workday):
        """根据时间获取建议"""
        suggestions = {
            'morning': '早晨适合分享一些充满活力的内容',
            'forenoon': '上午适合分享工作或学习相关的内容',
            'noon': '中午适合分享轻松的内容',
            'afternoon': '下午适合分享工作心得或生活感悟',
            'evening': '晚上适合分享一天总结或生活片段',
            'night': '深夜适合分享内心感受或思考'
        }
        
        base_suggestion = suggestions.get(time_period, '适合分享生活内容')
        
        if is_workday:
            return f"{base_suggestion}，今天是工作日"
        else:
            return f"{base_suggestion}，今天是周末"
    
    def _analyze_activity_context(self, recent_posts, recent_comments):
        """分析活动上下文"""
        # 计算发帖频率
        if recent_posts:
            latest_post = recent_posts[0]
            time_since_last_post = (datetime.now() - latest_post['created_at']).total_seconds() / 3600
            
            if time_since_last_post < 2:
                activity_level = 'very_active'
                activity_desc = '非常活跃'
            elif time_since_last_post < 6:
                activity_level = 'active'
                activity_desc = '活跃'
            elif time_since_last_post < 24:
                activity_level = 'normal'
                activity_desc = '正常'
            else:
                activity_level = 'quiet'
                activity_desc = '安静'
        else:
            activity_level = 'new'
            activity_desc = '新手'
            time_since_last_post = 0
        
        # 分析互动情况
        interaction_count = len(recent_comments)
        if interaction_count > 5:
            interaction_level = 'high'
            interaction_desc = '互动频繁'
        elif interaction_count > 2:
            interaction_level = 'medium'
            interaction_desc = '有互动'
        else:
            interaction_level = 'low'
            interaction_desc = '互动较少'
        
        return {
            'activity_level': activity_level,
            'activity_desc': activity_desc,
            'time_since_last_post': time_since_last_post,
            'interaction_level': interaction_level,
            'interaction_desc': interaction_desc,
            'suggestion': self._get_activity_suggestion(activity_level, interaction_level)
        }
    
    def _get_activity_suggestion(self, activity_level, interaction_level):
        """根据活动水平获取建议"""
        if activity_level == 'very_active':
            return '最近很活跃，可以适当放慢节奏，分享一些深度内容'
        elif activity_level == 'active':
            return '保持活跃，可以继续分享有趣的内容'
        elif activity_level == 'normal':
            return '活动正常，适合分享日常内容'
        elif activity_level == 'quiet':
            return '最近比较安静，可以分享一些生活动态'
        else:
            return '刚开始使用，可以分享一些自我介绍或生活内容'
    
    def _analyze_emotion_context(self, recent_posts, recent_comments):
        """分析情感上下文"""
        emotion_keywords = {
            'positive': ['开心', '快乐', '高兴', '幸福', '喜悦', '兴奋', '愉快', '满足', '美好'],
            'negative': ['难过', '伤心', '悲伤', '痛苦', '失落', '沮丧', '忧郁', '累'],
            'calm': ['平静', '宁静', '安静', '平和', '淡然', '从容', '平静'],
            'thoughtful': ['思考', '感悟', '体会', '领悟', '明白', '懂得', '想']
        }
        
        emotion_counts = {'positive': 0, 'negative': 0, 'calm': 0, 'thoughtful': 0}
        
        # 分析最近动态的情感
        for post in recent_posts:
            content = post.get('content', '')
            for emotion, keywords in emotion_keywords.items():
                count = sum(1 for keyword in keywords if keyword in content)
                emotion_counts[emotion] += count
        
        # 分析最近评论的情感
        for comment in recent_comments:
            content = comment.get('content', '')
            for emotion, keywords in emotion_keywords.items():
                count = sum(1 for keyword in keywords if keyword in content)
                emotion_counts[emotion] += count
        
        # 找出主要情感
        if sum(emotion_counts.values()) > 0:
            main_emotion = max(emotion_counts, key=emotion_counts.get)
        else:
            main_emotion = 'neutral'
        
        # 情感倾向
        total = sum(emotion_counts.values())
        if total > 0:
            positive_ratio = emotion_counts['positive'] / total
            if positive_ratio > 0.6:
                emotion_trend = 'positive'
                emotion_trend_desc = '积极向上'
            elif positive_ratio > 0.4:
                emotion_trend = 'mixed'
                emotion_trend_desc = '情感丰富'
            else:
                emotion_trend = 'negative'
                emotion_trend_desc = '有些低落'
        else:
            emotion_trend = 'neutral'
            emotion_trend_desc = '情感平稳'
        
        return {
            'emotion_counts': emotion_counts,
            'main_emotion': main_emotion,
            'emotion_trend': emotion_trend,
            'emotion_trend_desc': emotion_trend_desc,
            'suggestion': self._get_emotion_suggestion(emotion_trend)
        }
    
    def _get_emotion_suggestion(self, emotion_trend):
        """根据情感趋势获取建议"""
        suggestions = {
            'positive': '心情很好，可以分享一些积极向上的内容',
            'mixed': '情感丰富，可以分享一些有深度的感悟',
            'negative': '心情有些低落，可以分享一些调整心态的内容',
            'neutral': '心情平稳，可以分享一些生活内容'
        }
        return suggestions.get(emotion_trend, '可以分享生活内容')
    
    def _analyze_theme_context(self, recent_posts, recent_comments):
        """分析主题上下文"""
        theme_keywords = {
            'work': ['工作', '项目', '任务', '同事', '会议', '加班'],
            'life': ['生活', '日常', '吃饭', '睡觉', '休息', '散步'],
            'learning': ['学习', '读书', '课程', '知识', '技能', '提升'],
            'social': ['朋友', '聚会', '交流', '聊天', '社交', '活动'],
            'thinking': ['思考', '感悟', '想法', '观点', '看法', '想法'],
            'emotion': ['心情', '情绪', '感受', '感觉', '心情', '情绪']
        }
        
        theme_counts = {theme: 0 for theme in theme_keywords.keys()}
        
        # 分析最近动态的主题
        for post in recent_posts:
            content = post.get('content', '')
            for theme, keywords in theme_keywords.items():
                count = sum(1 for keyword in keywords if keyword in content)
                theme_counts[theme] += count
        
        # 分析最近评论的主题
        for comment in recent_comments:
            content = comment.get('content', '')
            for theme, keywords in theme_keywords.items():
                count = sum(1 for keyword in keywords if keyword in content)
                theme_counts[theme] += count
        
        # 找出主要主题
        if sum(theme_counts.values()) > 0:
            main_theme = max(theme_counts, key=theme_counts.get)
        else:
            main_theme = 'general'
        
        # 主题多样性
        active_themes = [theme for theme, count in theme_counts.items() if count > 0]
        theme_diversity = len(active_themes)
        
        return {
            'theme_counts': theme_counts,
            'main_theme': main_theme,
            'active_themes': active_themes,
            'theme_diversity': theme_diversity,
            'suggestion': self._get_theme_suggestion(main_theme, theme_diversity)
        }
    
    def _get_theme_suggestion(self, main_theme, diversity):
        """根据主题获取建议"""
        theme_suggestions = {
            'work': '最近工作相关内容较多，可以分享一些工作心得',
            'life': '最近生活内容较多，可以继续分享生活片段',
            'learning': '最近学习内容较多，可以分享学习心得',
            'social': '最近社交内容较多，可以分享社交感悟',
            'thinking': '最近思考内容较多，可以分享深度思考',
            'emotion': '最近情感内容较多，可以分享情感感悟',
            'general': '内容比较多样，可以继续分享各种内容'
        }
        
        base_suggestion = theme_suggestions.get(main_theme, '可以分享生活内容')
        
        if diversity > 3:
            return f"{base_suggestion}，主题很丰富"
        elif diversity > 1:
            return f"{base_suggestion}，主题比较多样"
        else:
            return f"{base_suggestion}，可以尝试更多主题"
    
    def _summarize_situation(self, time_context, activity_context, emotion_context, theme_context):
        """总结整体情况"""
        situation_parts = []
        
        # 时间
        situation_parts.append(f"现在是{time_context['time_desc']}")
        
        # 活动
        situation_parts.append(f"最近{activity_context['activity_desc']}")
        
        # 情感
        situation_parts.append(f"情感{emotion_context['emotion_trend_desc']}")
        
        # 主题
        theme_names = {
            'work': '工作', 'life': '生活', 'learning': '学习',
            'social': '社交', 'thinking': '思考', 'emotion': '情感', 'general': '综合'
        }
        main_theme_name = theme_names.get(theme_context['main_theme'], '综合')
        situation_parts.append(f"主要关注{main_theme_name}")
        
        return '，'.join(situation_parts) + '。'
    
    def generate_context_aware_content(self, robot_id, context):
        """基于上下文生成内容"""
        # 根据上下文选择内容类型
        content_type = self._select_content_type(context)
        
        # 根据上下文选择情感
        emotion = self._select_emotion(context)
        
        # 根据上下文选择主题
        theme = self._select_theme(context)
        
        # 生成内容
        content = self._generate_content(content_type, emotion, theme, context)
        
        return {
            'success': True,
            'content': content,
            'content_type': content_type,
            'emotion': emotion,
            'theme': theme,
            'context_used': True
        }
    
    def _select_content_type(self, context):
        """根据上下文选择内容类型"""
        time_period = context['time_context']['time_period']
        activity_level = context['activity_context']['activity_level']
        
        if time_period in ['morning', 'forenoon']:
            return 'morning_reflection'
        elif time_period == 'noon':
            return 'lunch_break'
        elif time_period == 'afternoon':
            return 'work_summary'
        elif time_period == 'evening':
            return 'daily_summary'
        elif time_period == 'night':
            return 'night_thought'
        else:
            return 'general'
    
    def _select_emotion(self, context):
        """根据上下文选择情感"""
        emotion_trend = context['emotion_context']['emotion_trend']
        
        if emotion_trend == 'positive':
            return 'happy'
        elif emotion_trend == 'negative':
            return 'calm'
        else:
            return 'thoughtful'
    
    def _select_theme(self, context):
        """根据上下文选择主题"""
        main_theme = context['theme_context']['main_theme']
        theme_diversity = context['theme_context']['theme_diversity']
        
        if theme_diversity > 3:
            # 主题多样，随机选择一个新主题
            new_themes = ['life', 'thinking', 'emotion']
            return random.choice(new_themes)
        else:
            return main_theme
    
    def _generate_content(self, content_type, emotion, theme, context):
        """生成内容"""
        templates = {
            'morning_reflection': [
                "早晨醒来，{emotion}，{theme}的感觉真好。",
                "新的一天开始了，{emotion}，准备{theme}。",
                "早晨的阳光很温暖，{emotion}，{theme}。"
            ],
            'lunch_break': [
                "中午休息一下，{emotion}，{theme}。",
                "午饭时间，{emotion}，{theme}。",
                "休息一下，{emotion}，{theme}。"
            ],
            'work_summary': [
                "下午了，{emotion}，{theme}。",
                "工作间隙，{emotion}，{theme}。",
                "下午茶时间，{emotion}，{theme}。"
            ],
            'daily_summary': [
                "晚上总结一下，{emotion}，{theme}。",
                "一天结束了，{emotion}，{theme}。",
                "晚上放松一下，{emotion}，{theme}。"
            ],
            'night_thought': [
                "深夜了，{emotion}，{theme}。",
                "夜深人静，{emotion}，{theme}。",
                "睡前思考，{emotion}，{theme}。"
            ],
            'general': [
                "{emotion}，{theme}。",
                "现在{emotion}，{theme}。",
                "感觉{emotion}，{theme}。"
            ]
        }
        
        # 获取模板
        type_templates = templates.get(content_type, templates['general'])
        template = random.choice(type_templates)
        
        # 准备变量
        emotion_desc = self._get_emotion_description(emotion)
        theme_desc = self._get_theme_description(theme)
        
        # 应用模板
        content = template.format(emotion=emotion_desc, theme=theme_desc)
        
        return content
    
    def _get_emotion_description(self, emotion):
        """获取情感描述"""
        emotion_descriptions = {
            'happy': '心情不错',
            'sad': '有点伤感',
            'calm': '心情平静',
            'excited': '很兴奋',
            'anxious': '有点焦虑',
            'angry': '有点生气',
            'neutral': '心情还好',
            'thoughtful': '有所感悟'
        }
        return emotion_descriptions.get(emotion, '心情还好')
    
    def _get_theme_description(self, theme):
        """获取主题描述"""
        theme_descriptions = {
            'work': '工作很充实',
            'life': '生活很美好',
            'learning': '学到了很多',
            'social': '和朋友相处愉快',
            'thinking': '思考了很多',
            'emotion': '情感很丰富',
            'general': '感觉不错'
        }
        return theme_descriptions.get(theme, '感觉不错')
