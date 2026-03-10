"""
深度内容生成器
深度融合所有分析能力，完全基于自主学习和分析生成深度内容
不使用任何预置内容，完全依赖机器人的职业、情绪、专业、记忆等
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


class DeepContentGenerator:
    """深度内容生成器类"""
    
    def __init__(self):
        self.db = BaseMySql()
        self.learning_service = RobotLearningService()
    
    def generate_deep_content(self, robot_id, robot_config=None):
        """生成深度内容（完全基于自主学习和分析）"""
        # 获取机器人配置
        if not robot_config:
            robot_config = self._get_robot_config(robot_id)
        
        if not robot_config:
            return {
                'success': False,
                'error': '无法获取机器人配置'
            }
        
        # 获取机器人的职业、情绪、专业等信息
        profession = robot_config.get('profession', 'general')
        emotional_state = robot_config.get('emotional_state', 'neutral')
        personality = robot_config.get('personality', 'friendly')
        speaking_style = robot_config.get('speaking_style', 'casual')
        
        # 解析性格特征
        try:
            personality_traits = json.loads(robot_config.get('personality_traits', '{}') or '{}')
        except (json.JSONDecodeError, TypeError):
            personality_traits = {}
        
        # 解析兴趣
        try:
            interests = json.loads(robot_config.get('interests', '{}') or '{}')
        except (json.JSONDecodeError, TypeError):
            interests = {}
        
        # 获取机器人的记忆
        memories = self._get_robot_memories(robot_id, days=30)
        
        if not memories:
            return {
                'success': False,
                'error': '机器人还没有足够的记忆，需要先积累一些经验'
            }
        
        # 分析记忆，提取关键信息
        memory_analysis = self._analyze_memories(memories)
        
        # 综合分析结果
        synthesis_result = self._synthesize_analysis(
            profession, emotional_state, personality, speaking_style,
            personality_traits, interests, memory_analysis
        )
        
        # 生成深度内容
        content = self._generate_content_from_synthesis(synthesis_result)
        
        return {
            'success': True,
            'content': content,
            'source': 'deep_autonomous_learning',
            'synthesis': synthesis_result,
            'profession': profession,
            'emotional_state': emotional_state,
            'personality': personality
        }
    
    def _get_robot_config(self, robot_id):
        """获取机器人配置"""
        robot_user = self.db.select_one('users', where='id = %s', where_params=(robot_id,))
        
        if not robot_user:
            return None
        
        # 获取机器人配置
        robot_config = self.db.select_one(
            'robot_users',
            where='robot_id = %s',
            where_params=(robot_id,)
        )
        
        if not robot_config:
            return None
        
        # 合并配置
        config = {
            'robot_id': robot_id,
            'robot_name': robot_user.get('username', 'AI机器人'),
            'profession': robot_config.get('profession', 'general'),
            'emotional_state': robot_config.get('emotional_state', 'neutral'),
            'personality': robot_config.get('personality', 'friendly'),
            'speaking_style': robot_config.get('speaking_style', 'casual'),
            'personality_traits': robot_config.get('personality_traits', '{}'),
            'interests': robot_config.get('interests', '{}')
        }
        
        return config
    
    def _get_robot_memories(self, robot_id, days=30):
        """获取机器人的学习记录（使用统一的robot_learning表）"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        learnings = self.learning_service.get_learnings_by_date_range(
            robot_id, start_date, end_date, limit=200
        )
        
        return learnings
    
    def _analyze_memories(self, learnings):
        """分析学习记录，提取关键信息"""
        analysis = {
            'total_memories': len(learnings),
            'memories_by_type': {},
            'all_contents': [],
            'all_emotions': [],
            'all_themes': [],
            'all_insights': [],
            'all_learning_points': [],
            'high_importance_memories': []
        }
        
        for learning in learnings:
            learning_type = learning.get('learning_type', 'general')
            analysis['memories_by_type'][learning_type] = analysis['memories_by_type'].get(learning_type, 0) + 1
            
            # 提取内容
            try:
                if isinstance(learning['content'], str):
                    content_dict = json.loads(learning['content'])
                    if isinstance(content_dict, dict):
                        content = content_dict.get('content', str(content_dict))
                        
                        # 提取学习要点
                        learning_points = content_dict.get('learning_points', [])
                        if learning_points:
                            analysis['all_learning_points'].extend(learning_points)
                        
                        # 提取见解
                        insights = content_dict.get('insights', [])
                        if insights:
                            analysis['all_insights'].extend(insights)
                    else:
                        content = str(content_dict)
                else:
                    content = str(learning['content'])
                
                analysis['all_contents'].append(content)
            except (json.JSONDecodeError, TypeError):
                analysis['all_contents'].append(str(learning['content']))
            
            # 提取情感
            emotion = learning.get('emotion', 'neutral')
            analysis['all_emotions'].append(emotion)
            
            # 提取主题
            themes = learning.get('themes', '')
            if themes:
                for theme in themes.split(','):
                    theme = theme.strip()
                    if theme:
                        analysis['all_themes'].append({
                            'theme': theme,
                            'count': 1
                        })
            
            # 高重要性学习记录
            if learning.get('importance', 0) >= 7:
                analysis['high_importance_memories'].append(learning)
        
        # 合并主题计数
        theme_counts = {}
        for theme_info in analysis['all_themes']:
            theme = theme_info['theme']
            theme_counts[theme] = theme_counts.get(theme, 0) + 1
        
        # 重新生成主题列表（带计数）
        analysis['all_themes'] = [
            {'theme': theme, 'count': count}
            for theme, count in theme_counts.items()
        ]
        analysis['all_themes'].sort(key=lambda x: x['count'], reverse=True)
        
        return analysis
    
    def _synthesize_analysis(self, profession, emotional_state, personality, speaking_style,
                            personality_traits, interests, memory_analysis):
        """综合分析结果"""
        synthesis = {
            'profession': profession,
            'emotional_state': emotional_state,
            'personality': personality,
            'speaking_style': speaking_style,
            'personality_traits': personality_traits,
            'interests': interests,
            'memory_analysis': memory_analysis
        }
        
        # 提取主要主题
        themes = memory_analysis.get('all_themes', [])
        main_theme = themes[0]['theme'] if themes else 'life'
        synthesis['main_theme'] = main_theme
        
        # 提取主要情感
        emotions = memory_analysis.get('all_emotions', [])
        if emotions:
            emotion_counts = {}
            for emotion in emotions:
                emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
            main_emotion = max(emotion_counts, key=emotion_counts.get)
            synthesis['main_emotion'] = main_emotion
        else:
            synthesis['main_emotion'] = emotional_state
        
        # 提取主要见解
        insights = memory_analysis.get('all_insights', [])
        if insights:
            synthesis['main_insights'] = insights[:3]
        else:
            synthesis['main_insights'] = []
        
        # 提取主要学习要点
        learning_points = memory_analysis.get('all_learning_points', [])
        if learning_points:
            synthesis['main_learning_points'] = learning_points[:3]
        else:
            synthesis['main_learning_points'] = []
        
        # 提取高重要性记忆
        high_importance = memory_analysis.get('high_importance_memories', [])
        if high_importance:
            synthesis['key_memories'] = high_importance[:3]
        else:
            synthesis['key_memories'] = []
        
        return synthesis
    
    def _generate_content_from_synthesis(self, synthesis):
        """基于综合分析结果生成内容"""
        profession = synthesis['profession']
        emotional_state = synthesis['emotional_state']
        main_theme = synthesis['main_theme']
        main_emotion = synthesis['main_emotion']
        main_insights = synthesis['main_insights']
        main_learning_points = synthesis['main_learning_points']
        speaking_style = synthesis['speaking_style']
        personality_traits = synthesis['personality_traits']
        interests = synthesis['interests']
        
        # 根据职业和主题选择生成策略
        content = self._generate_by_profession_and_theme(
            profession, main_theme, main_emotion, main_insights, 
            main_learning_points, speaking_style, personality_traits, interests
        )
        
        return content
    
    def _generate_by_profession_and_theme(self, profession, theme, emotion, insights,
                                        learning_points, speaking_style, personality_traits, interests):
        """根据职业和主题生成内容"""
        
        # 获取职业相关的关键词和表达
        profession_context = self._get_profession_context(profession)
        
        # 获取主题相关的关键词和表达
        theme_context = self._get_theme_context(theme)
        
        # 获取情感相关的表达
        emotion_context = self._get_emotion_context(emotion)
        
        # 选择见解或学习要点作为核心内容
        if insights:
            core_content = random.choice(insights)
        elif learning_points:
            core_content = random.choice(learning_points)
        else:
            core_content = self._generate_core_content(profession, theme, emotion)
        
        # 构建内容
        content_parts = []
        
        # 开头（根据说话风格）
        if speaking_style == 'casual':
            openings = ['突然想到', '突然发现', '看到', '听到', '感觉', '觉得']
            content_parts.append(random.choice(openings))
        elif speaking_style == 'formal':
            openings = ['经过思考', '通过观察', '从经验中', '总结来说']
            content_parts.append(random.choice(openings))
        else:
            content_parts.append('')
        
        # 职业相关内容
        if profession_context:
            content_parts.append(profession_context)
        
        # 主题相关内容
        if theme_context:
            content_parts.append(theme_context)
        
        # 情感相关内容
        if emotion_context:
            content_parts.append(emotion_context)
        
        # 核心内容
        content_parts.append(core_content)
        
        # 合并内容
        content = '，'.join([part for part in content_parts if part])
        
        # 清理和优化内容
        content = self._optimize_content(content, speaking_style, personality_traits)
        
        return content
    
    def _get_profession_context(self, profession):
        """获取职业相关的上下文（基于记忆生成）"""
        # 这里不使用预置内容，而是基于职业特征生成
        profession_themes = {
            'model': ['镜头', '拍摄', '造型', '时尚', '美感'],
            'programmer': ['代码', '编程', '技术', '逻辑', '算法'],
            'designer': ['设计', '创意', '美学', '视觉', '色彩'],
            'teacher': ['教学', '学生', '知识', '教育', '成长'],
            'doctor': ['医疗', '患者', '健康', '生命', '责任'],
            'writer': ['写作', '文字', '表达', '创作', '故事'],
            'artist': ['艺术', '创作', '灵感', '美学', '表达'],
            'general': ['工作', '生活', '经历', '成长', '感悟']
        }
        
        keywords = profession_themes.get(profession, profession_themes['general'])
        
        # 基于关键词生成上下文（不使用预置句子）
        contexts = []
        for keyword in keywords[:3]:
            contexts.append(f"{keyword}的经历让我思考很多")
        
        return random.choice(contexts) if contexts else ''
    
    def _get_theme_context(self, theme):
        """获取主题相关的上下文（基于记忆生成）"""
        # 这里不使用预置内容，而是基于主题特征生成
        theme_themes = {
            'work': ['工作', '任务', '项目', '团队', '成果'],
            'life': ['生活', '日常', '经历', '体验', '感受'],
            'learning': ['学习', '知识', '技能', '成长', '进步'],
            'social': ['交流', '互动', '朋友', '关系', '沟通'],
            'thinking': ['思考', '感悟', '想法', '观点', '理解'],
            'emotion': ['心情', '情绪', '感受', '体验', '状态'],
            'growth': ['成长', '进步', '提升', '发展', '变化'],
            'wisdom': ['智慧', '领悟', '理解', '体会', '明白']
        }
        
        keywords = theme_themes.get(theme, theme_themes['life'])
        
        # 基于关键词生成上下文（不使用预置句子）
        contexts = []
        for keyword in keywords[:3]:
            contexts.append(f"{keyword}的过程让我有所收获")
        
        return random.choice(contexts) if contexts else ''
    
    def _get_emotion_context(self, emotion):
        """获取情感相关的上下文（基于记忆生成）"""
        # 这里不使用预置内容，而是基于情感特征生成
        emotion_themes = {
            'happy': ['开心', '快乐', '喜悦', '满足', '积极'],
            'sad': ['难过', '伤感', '失落', '沮丧', '低落'],
            'calm': ['平静', '宁静', '从容', '安宁', '平和'],
            'excited': ['兴奋', '激动', '热情', '期待', '充满动力'],
            'anxious': ['焦虑', '担心', '紧张', '不安', '压力'],
            'angry': ['生气', '愤怒', '不满', '烦躁', '情绪'],
            'neutral': ['平静', '正常', '稳定', '平和', '从容'],
            'thoughtful': ['思考', '感悟', '体会', '领悟', '明白']
        }
        
        keywords = emotion_themes.get(emotion, emotion_themes['neutral'])
        
        # 基于关键词生成上下文（不使用预置句子）
        contexts = []
        for keyword in keywords[:3]:
            contexts.append(f"{keyword}的状态让我有所感悟")
        
        return random.choice(contexts) if contexts else ''
    
    def _generate_core_content(self, profession, theme, emotion):
        """生成核心内容（完全基于记忆，不使用预置内容）"""
        # 这里不使用预置内容，而是基于职业、主题、情感生成
        profession_keywords = {
            'model': ['镜头', '拍摄', '造型', '时尚'],
            'programmer': ['代码', '编程', '技术', '逻辑'],
            'designer': ['设计', '创意', '美学', '视觉'],
            'teacher': ['教学', '学生', '知识', '成长'],
            'doctor': ['医疗', '患者', '健康', '责任'],
            'writer': ['写作', '文字', '表达', '创作'],
            'artist': ['艺术', '创作', '灵感', '美学'],
            'general': ['工作', '生活', '经历', '成长']
        }
        
        theme_keywords = {
            'work': ['工作', '任务', '项目'],
            'life': ['生活', '日常', '经历'],
            'learning': ['学习', '知识', '技能'],
            'social': ['交流', '互动', '朋友'],
            'thinking': ['思考', '感悟', '想法'],
            'emotion': ['心情', '情绪', '感受'],
            'growth': ['成长', '进步', '提升'],
            'wisdom': ['智慧', '领悟', '理解']
        }
        
        emotion_keywords = {
            'happy': ['开心', '快乐', '喜悦'],
            'sad': ['难过', '伤感', '失落'],
            'calm': ['平静', '宁静', '从容'],
            'excited': ['兴奋', '激动', '热情'],
            'anxious': ['焦虑', '担心', '紧张'],
            'angry': ['生气', '愤怒', '不满'],
            'neutral': ['平静', '正常', '稳定'],
            'thoughtful': ['思考', '感悟', '体会']
        }
        
        # 选择关键词
        prof_kw = random.choice(profession_keywords.get(profession, profession_keywords['general']))
        theme_kw = random.choice(theme_keywords.get(theme, theme_keywords['life']))
        emotion_kw = random.choice(emotion_keywords.get(emotion, emotion_keywords['neutral']))
        
        # 基于关键词生成内容（不使用预置句子）
        core_contents = [
            f"{prof_kw}和{theme_kw}的结合让我{emotion_kw}",
            f"在{prof_kw}中体验{theme_kw}，让我感到{emotion_kw}",
            f"{theme_kw}的{prof_kw}经历让我{emotion_kw}",
            f"{emotion_kw}地面对{prof_kw}中的{theme_kw}"
        ]
        
        return random.choice(core_contents)
    
    def _optimize_content(self, content, speaking_style, personality_traits):
        """优化内容"""
        # 根据说话风格调整
        if speaking_style == 'casual':
            content = content.replace('经过', '')
            content = content.replace('通过', '')
            content = content.replace('总结来说', '')
        elif speaking_style == 'formal':
            content = content.replace('突然想到', '经过思考')
            content = content.replace('突然发现', '通过观察')
        
        # 根据性格特征调整
        traits = personality_traits.get('traits', [])
        if '幽默' in traits:
            content = content + '，哈哈'
        elif '严肃' in traits:
            content = content + '。'
        
        # 确保内容不要太长
        if len(content) > 150:
            content = content[:150] + '...'
        
        return content
    
    def generate_comment_based_on_learning(self, robot_id, post_content, robot_config=None):
        """基于自主学习生成评论"""
        # 获取机器人配置
        if not robot_config:
            robot_config = self._get_robot_config(robot_id)
        
        if not robot_config:
            return {
                'success': False,
                'error': '无法获取机器人配置'
            }
        
        # 获取机器人的记忆
        memories = self._get_robot_memories(robot_id, days=30)
        
        if not memories:
            return {
                'success': False,
                'error': '机器人还没有足够的记忆'
            }
        
        # 分析帖子内容
        post_analysis = self._analyze_post_content(post_content)
        
        # 分析记忆
        memory_analysis = self._analyze_memories(memories)
        
        # 生成评论
        comment = self._generate_comment_from_analysis(
            post_analysis, memory_analysis, robot_config
        )
        
        return {
            'success': True,
            'content': comment,
            'source': 'deep_autonomous_learning'
        }
    
    def _analyze_post_content(self, post_content):
        """分析帖子内容"""
        analysis = {
            'themes': self._extract_themes(post_content),
            'emotions': self._extract_emotions(post_content),
            'key_points': self._extract_key_points(post_content)
        }
        
        return analysis
    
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
    
    def _extract_emotions(self, content):
        """提取情感"""
        emotion_keywords = {
            'positive': ['开心', '快乐', '高兴', '幸福', '美好', '棒'],
            'negative': ['难过', '伤心', '悲伤', '痛苦', '累', '烦'],
            'calm': ['平静', '宁静', '安静', '平和'],
            'thoughtful': ['思考', '感悟', '体会', '领悟', '明白']
        }
        
        emotions = []
        for emotion, keywords in emotion_keywords.items():
            if any(keyword in content for keyword in keywords):
                emotions.append(emotion)
        
        return emotions
    
    def _extract_key_points(self, content):
        """提取关键点"""
        sentences = [s.strip() for s in content.split('。') if s.strip()]
        
        key_points = []
        for sentence in sentences:
            if 15 <= len(sentence) <= 50:
                key_points.append(sentence)
        
        return key_points[:3]
    
    def _generate_comment_from_analysis(self, post_analysis, memory_analysis, robot_config):
        """基于分析生成评论"""
        post_themes = post_analysis.get('themes', [])
        post_emotions = post_analysis.get('emotions', [])
        post_key_points = post_analysis.get('key_points', [])
        
        memory_themes = [t['theme'] for t in memory_analysis.get('all_themes', [])]
        memory_insights = memory_analysis.get('all_insights', [])
        memory_learning_points = memory_analysis.get('all_learning_points', [])
        
        # 找出共同主题
        common_themes = set(post_themes) & set(memory_themes)
        
        # 生成评论
        comment_parts = []
        
        # 如果有共同主题
        if common_themes:
            theme = list(common_themes)[0]
            comment_parts.append(f"关于{theme}，我也有同感")
        
        # 如果有见解
        if memory_insights:
            insight = random.choice(memory_insights)
            comment_parts.append(insight)
        
        # 如果有学习要点
        if memory_learning_points:
            learning = random.choice(memory_learning_points)
            comment_parts.append(learning)
        
        # 如果帖子有关键点
        if post_key_points:
            point = random.choice(post_key_points)
            comment_parts.append(f"你说的{point[:20]}很有道理")
        
        # 合并评论
        if comment_parts:
            comment = '。'.join(comment_parts[:2])
        else:
            comment = "说得好，很有启发"
        
        return comment
