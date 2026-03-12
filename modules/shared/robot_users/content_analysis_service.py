"""
内容分析和总结服务
让AI机器人具备提炼、总结和概括的能力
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


class ContentAnalysisService:
    """内容分析和总结服务类"""
    
    def __init__(self):
        self.db = BaseMySql()
        self.learning_service = RobotLearningService()
    
    def extract_key_points(self, content, max_points=5):
        """从内容中提炼关键点"""
        key_points = []
        
        # 按句号、问号、感叹号分割
        sentences = [s.strip() for s in content.split('。') if s.strip()]
        sentences += [s.strip() for s in content.split('！') if s.strip()]
        sentences += [s.strip() for s in content.split('？') if s.strip()]
        
        # 去重
        unique_sentences = list(set(sentences))
        
        # 按长度排序，优先选择中等长度的句子（通常更有信息量）
        scored_sentences = []
        for sentence in unique_sentences:
            score = 0
            length = len(sentence)
            
            # 长度评分（20-50字最佳）
            if 20 <= length <= 50:
                score += 10
            elif 10 <= length < 20:
                score += 7
            elif 50 < length <= 80:
                score += 5
            elif length > 80:
                score += 3
            
            # 关键词评分
            keywords = ['人生', '生活', '成长', '学习', '工作', '感悟', '思考', 
                       '希望', '梦想', '坚持', '努力', '快乐', '幸福', '智慧',
                       '重要', '关键', '核心', '本质', '真正', '其实']
            for keyword in keywords:
                if keyword in sentence:
                    score += 3
            
            # 否定词评分（通常更有深度）
            negative_words = ['不', '没', '别', '不要', '不能', '不是']
            for word in negative_words:
                if word in sentence:
                    score += 2
            
            scored_sentences.append((sentence, score))
        
        # 按评分排序
        scored_sentences.sort(key=lambda x: x[1], reverse=True)
        
        # 取前N个关键点
        for sentence, score in scored_sentences[:max_points]:
            key_points.append(sentence)
        
        return key_points
    
    def summarize_content(self, content, max_length=100):
        """概括内容，生成简短摘要"""
        key_points = self.extract_key_points(content, max_points=3)
        
        if not key_points:
            return content[:max_length]
        
        # 合并关键点
        summary = '。'.join(key_points[:2])
        
        # 控制长度
        if len(summary) > max_length:
            summary = summary[:max_length] + '...'
        
        return summary
    
    def extract_themes(self, content):
        """从内容中提取主题"""
        theme_keywords = {
            '成长': ['成长', '进步', '提升', '学习', '发展', '改变', '进步'],
            '生活': ['生活', '日常', '日子', '平凡', '简单', '生活'],
            '工作': ['工作', '事业', '职业', '职场', '项目', '任务'],
            '情感': ['心情', '情绪', '感受', '感觉', '快乐', '幸福', '难过'],
            '思考': ['思考', '感悟', '体会', '领悟', '明白', '懂得', '想'],
            '人际关系': ['朋友', '同事', '家人', '关系', '相处', '交流'],
            '梦想': ['梦想', '目标', '理想', '追求', '向往', '希望'],
            '坚持': ['坚持', '努力', '奋斗', '不放弃', '继续', '坚持'],
            '智慧': ['智慧', '聪明', '明白', '懂得', '领悟', '深刻'],
            '时间': ['时间', '岁月', '时光', '日子', '年', '月', '日']
        }
        
        themes = []
        content_lower = content.lower()
        
        for theme, keywords in theme_keywords.items():
            count = sum(1 for keyword in keywords if keyword in content_lower)
            if count > 0:
                themes.append({
                    'theme': theme,
                    'count': count,
                    'relevance': min(count * 10, 100)
                })
        
        # 按相关性排序
        themes.sort(key=lambda x: x['relevance'], reverse=True)
        
        return themes[:5]
    
    def analyze_emotion(self, content):
        """分析内容的情感倾向"""
        emotion_keywords = {
            'positive': {
                'happy': ['开心', '快乐', '高兴', '幸福', '喜悦', '兴奋', '愉快', '满足', '美好', '棒'],
                'hopeful': ['希望', '期待', '向往', '梦想', '相信', '充满', '期待'],
                'grateful': ['感谢', '感激', '感恩', '珍惜', '感谢', '谢谢'],
                'confident': ['自信', '相信', '肯定', '确定', '一定', '相信']
            },
            'negative': {
                'sad': ['难过', '伤心', '悲伤', '痛苦', '失落', '沮丧', '忧郁', '伤心'],
                'anxious': ['焦虑', '担心', '紧张', '不安', '害怕', '恐惧', '担心'],
                'angry': ['生气', '愤怒', '不满', '抱怨', '讨厌', '烦']
            },
            'neutral': {
                'calm': ['平静', '宁静', '安静', '平和', '淡然', '从容', '平静'],
                'thoughtful': ['思考', '感悟', '体会', '领悟', '明白', '懂得', '想'],
                'reflective': ['反思', '回顾', '总结', '想', '思考', '反思']
            }
        }
        
        emotion_scores = {}
        content_lower = content.lower()
        
        for category, emotions in emotion_keywords.items():
            category_score = 0
            for emotion, keywords in emotions.items():
                score = sum(1 for keyword in keywords if keyword in content_lower)
                if score > 0:
                    category_score += score
                    if emotion not in emotion_scores:
                        emotion_scores[emotion] = 0
                    emotion_scores[emotion] += score
            
            if category_score > 0:
                emotion_scores[category] = emotion_scores.get(category, 0) + category_score
        
        # 找出主要情感
        if emotion_scores:
            main_emotion = max(emotion_scores, key=emotion_scores.get)
            return {
                'main_emotion': main_emotion,
                'all_emotions': emotion_scores,
                'sentiment': 'positive' if main_emotion in ['happy', 'hopeful', 'grateful', 'confident'] 
                            else 'negative' if main_emotion in ['sad', 'anxious', 'angry']
                            else 'neutral'
            }
        
        return {
            'main_emotion': 'neutral',
            'all_emotions': {},
            'sentiment': 'neutral'
        }
    
    def extract_insights(self, content):
        """从内容中提取见解和智慧"""
        insights = []
        
        # 提取包含"是"、"就是"、"要"、"应该"等词的句子
        sentences = [s.strip() for s in content.split('。') if s.strip()]
        
        insight_patterns = [
            '是', '就是', '要', '应该', '必须', '真正', '其实', 
            '重要的', '关键', '核心', '本质', '智慧', '道理'
        ]
        
        for sentence in sentences:
            if any(pattern in sentence for pattern in insight_patterns):
                # 检查句子长度和结构
                if 15 <= len(sentence) <= 60:
                    insights.append(sentence)
        
        return insights[:3]
    
    def generate_summary_from_multiple(self, contents, max_length=150):
        """从多条内容中生成综合摘要"""
        if not contents:
            return ''
        
        # 提取所有关键点
        all_key_points = []
        for content in contents:
            key_points = self.extract_key_points(content, max_points=2)
            all_key_points.extend(key_points)
        
        # 去重
        unique_points = list(set(all_key_points))
        
        # 按长度排序，选择中等长度的
        scored_points = []
        for point in unique_points:
            score = 0
            length = len(point)
            
            if 20 <= length <= 40:
                score += 10
            elif 10 <= length < 20:
                score += 7
            elif 40 < length <= 60:
                score += 5
            
            scored_points.append((point, score))
        
        scored_points.sort(key=lambda x: x[1], reverse=True)
        
        # 选择前3个点
        selected_points = [p[0] for p in scored_points[:3]]
        
        # 生成摘要
        summary = '。'.join(selected_points)
        
        if len(summary) > max_length:
            summary = summary[:max_length] + '...'
        
        return summary
    
    def extract_learning_points(self, content):
        """从内容中提取学习要点"""
        learning_patterns = [
            '学到了', '明白', '懂得', '领悟', '体会', '发现', 
            '认识到', '意识到', '学会', '掌握', '理解', '觉得',
            '感觉', '觉得', '觉得', '觉得', '觉得', '觉得'
        ]
        
        learning_points = []
        sentences = [s.strip() for s in content.split('。') if s.strip()]
        sentences += [s.strip() for s in content.split('！') if s.strip()]
        sentences += [s.strip() for s in content.split('？') if s.strip()]
        
        for sentence in sentences:
            if any(pattern in sentence for pattern in learning_patterns):
                if 10 <= len(sentence) <= 50:
                    learning_points.append(sentence)
        
        if not learning_points:
            for sentence in sentences:
                if 15 <= len(sentence) <= 60:
                    learning_points.append(sentence)
        
        return learning_points[:5]


class MemorySynthesisService:
    """记忆综合服务类"""
    
    def __init__(self):
        self.db = BaseMySql()
        self.analysis_service = ContentAnalysisService()
        self.learning_service = RobotLearningService()
    
    def synthesize_memories(self, robot_id, memory_type=None, days=7, limit=10):
        """综合机器人的记忆，提取共性（使用统一的robot_learning表，排除自我反思和评论）"""
        # 获取最近N天的学习记录
        memories = self.learning_service.get_learnings(
            robot_id=robot_id,
            learning_type=memory_type,
            limit=limit
        )
        
        # 过滤掉自我反思和评论类型
        memories = [m for m in memories if m.get('learning_type') not in ['self_reflection', 'comment']]
        
        if not memories:
            return {
                'success': False,
                'message': '没有找到相关记忆'
            }
        
        # 提取所有内容
        contents = []
        for memory in memories:
            try:
                if isinstance(memory['content'], str):
                    contents.append(memory['content'])
                else:
                    content_dict = json.loads(memory['content'])
                    if isinstance(content_dict, dict):
                        contents.append(content_dict.get('content', str(content_dict)))
                    else:
                        contents.append(str(content_dict))
            except (json.JSONDecodeError, TypeError):
                contents.append(str(memory['content']))
        
        # 提取共同主题
        all_themes = []
        for content in contents:
            themes = self.analysis_service.extract_themes(content)
            all_themes.extend(themes)
        
        # 统计主题频率
        theme_counts = {}
        for theme_info in all_themes:
            theme = theme_info['theme']
            theme_counts[theme] = theme_counts.get(theme, 0) + 1
        
        # 排序主题
        sorted_themes = sorted(theme_counts.items(), key=lambda x: x[1], reverse=True)
        
        # 提取共同情感
        all_emotions = []
        for content in contents:
            emotion = self.analysis_service.analyze_emotion(content)
            all_emotions.append(emotion['main_emotion'])
        
        # 统计情感频率
        emotion_counts = {}
        for emotion in all_emotions:
            emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
        
        # 排序情感
        sorted_emotions = sorted(emotion_counts.items(), key=lambda x: x[1], reverse=True)
        
        # 生成综合摘要
        summary = self.analysis_service.generate_summary_from_multiple(contents)
        
        return {
            'success': True,
            'memories_count': len(memories),
            'common_themes': [{'theme': t[0], 'count': t[1]} for t in sorted_themes[:5]],
            'common_emotions': [{'emotion': e[0], 'count': e[1]} for e in sorted_emotions[:3]],
            'summary': summary,
            'key_insights': self._extract_common_insights(contents)
        }
    
    def _extract_common_insights(self, contents):
        """从多条内容中提取共同见解"""
        all_insights = []
        
        for content in contents:
            insights = self.analysis_service.extract_insights(content)
            all_insights.extend(insights)
        
        # 统计见解频率
        insight_counts = {}
        for insight in all_insights:
            # 简化见解，去除修饰词
            simplified = insight.replace('，', '').replace('。', '').strip()
            insight_counts[simplified] = insight_counts.get(simplified, 0) + 1
        
        # 排序
        sorted_insights = sorted(insight_counts.items(), key=lambda x: x[1], reverse=True)
        
        # 返回最常见的见解
        return [insight[0] for insight in sorted_insights[:3]]


class IntelligentContentGenerator:
    """智能内容生成器"""
    
    def __init__(self):
        self.db = BaseMySql()
        self.analysis_service = ContentAnalysisService()
        self.synthesis_service = MemorySynthesisService()
        self.learning_service = RobotLearningService()
    
    def generate_based_on_analysis(self, robot_id, api_key=None, robot_config=None):
        """基于分析和综合生成内容"""
        # 综合记忆
        synthesis_result = self.synthesis_service.synthesize_memories(robot_id, days=7)
        
        if not synthesis_result['success']:
            return {
                'success': False,
                'error': '无法综合记忆'
            }
        
        common_themes = synthesis_result['common_themes']
        common_emotions = synthesis_result['common_emotions']
        summary = synthesis_result['summary']
        key_insights = synthesis_result['key_insights']
        
        # 选择主要主题
        main_theme = common_themes[0]['theme'] if common_themes else '生活'
        main_emotion = common_emotions[0]['emotion'] if common_emotions else 'neutral'
        
        # 生成内容
        content = self._generate_content_from_synthesis(
            main_theme, main_emotion, summary, key_insights, robot_config
        )
        
        return {
            'success': True,
            'content': content,
            'source': 'intelligent_analysis',
            'synthesis': synthesis_result
        }
    
    def _generate_content_from_synthesis(self, theme, emotion, summary, insights, robot_config):
        """基于综合结果生成内容"""
        # 根据主题和情感选择模板
        templates = {
            '成长': [
                "这段时间{emotion}，{insight}。{summary}",
                "回想起{theme}的经历，{insight}。{summary}",
                "在{theme}的过程中，{insight}。{summary}"
            ],
            '生活': [
                "{emotion}的时候，{insight}。{summary}",
                "关于{theme}，{insight}。{summary}",
                "生活就是这样，{insight}。{summary}"
            ],
            '思考': [
                "{emotion}地思考，{insight}。{summary}",
                "关于{theme}，{insight}。{summary}",
                "思考{theme}，{insight}。{summary}"
            ],
            '工作': [
                "工作中{emotion}，{insight}。{summary}",
                "关于{theme}，{insight}。{summary}",
                "在{theme}方面，{insight}。{summary}"
            ]
        }
        
        # 获取模板
        theme_templates = templates.get(theme, templates['生活'])
        template = random.choice(theme_templates)
        
        # 准备变量
        emotion_desc = self._get_emotion_description(emotion)
        insight = insights[0] if insights else '有些感悟'
        
        # 应用模板
        content = template.format(
            emotion=emotion_desc,
            theme=theme,
            insight=insight,
            summary=summary
        )
        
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
            'hopeful': '充满希望',
            'grateful': '心怀感激',
            'confident': '充满信心',
            'thoughtful': '有所感悟',
            'reflective': '在反思'
        }
        return emotion_descriptions.get(emotion, '心情还好')
    
    def extract_and_learn(self, robot_id, content):
        """从内容中提取学习点并存储（使用统一的robot_learning表）"""
        # 提取学习要点
        learning_points = self.analysis_service.extract_learning_points(content)
        
        # 提取见解
        insights = self.analysis_service.extract_insights(content)
        
        # 存储学习记录
        if learning_points or insights:
            learning_content = json.dumps({
                'learning_points': learning_points,
                'insights': insights,
                'original_content': content[:100]
            }, ensure_ascii=False)
            
            emotion = self.analysis_service.analyze_emotion(content)['main_emotion']
            
            memory_id = self.learning_service.add_learning(
                robot_id=robot_id,
                learning_type='learning_extracted',
                content=learning_content,
                source_type='analysis',
                emotion=emotion,
                importance=7
            )
            return memory_id
        
        return None
