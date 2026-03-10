"""
个性化内容生成器
完全基于每个机器人独特的记忆、学习、性格、职业等生成个性化内容
确保每个机器人都有自己独特的表达方式和内容特色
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


class PersonalizedContentGenerator:
    """个性化内容生成器类"""
    
    def __init__(self):
        self.db = BaseMySql()
        self.learning_service = RobotLearningService()
    
    def generate_personalized_content(self, robot_id, robot_config=None):
        """生成个性化内容"""
        # 获取机器人配置
        if not robot_config:
            robot_config = self._get_robot_config(robot_id)
        
        if not robot_config:
            return {
                'success': False,
                'error': '无法获取机器人配置'
            }
        
        # 获取机器人的独特特征
        robot_profile = self._build_robot_profile(robot_id, robot_config)
        
        # 获取机器人的独特记忆和学习记录
        unique_memories = self._get_unique_memories(robot_id, robot_profile)
        
        # 基于独特记忆生成个性化内容
        if unique_memories:
            content = self._generate_from_unique_memories(robot_profile, unique_memories)
        else:
            # 如果没有记忆，生成基于机器人配置的初始内容
            content = self._generate_initial_content(robot_profile)
        
        return {
            'success': True,
            'content': content,
            'source': 'personalized_generation',
            'robot_profile': robot_profile,
            'memory_count': len(unique_memories)
        }
    
    def _build_robot_profile(self, robot_id, robot_config):
        """构建机器人个性化档案"""
        profile = {
            'robot_id': robot_id,
            'robot_name': robot_config.get('robot_name', 'AI机器人'),
            'profession': robot_config.get('profession', 'general'),
            'emotional_state': robot_config.get('emotional_state', 'neutral'),
            'personality': robot_config.get('personality', 'friendly'),
            'speaking_style': robot_config.get('speaking_style', 'casual'),
            'personality_traits': self._parse_json(robot_config.get('personality_traits', '{}')),
            'interests': self._parse_json(robot_config.get('interests', '{}')),
            'signature_phrases': self._extract_signature_phrases(robot_id),
            'frequent_topics': self._analyze_frequent_topics(robot_id),
            'emotional_patterns': self._analyze_emotional_patterns(robot_id),
            'content_preferences': self._analyze_content_preferences(robot_id)
        }
        
        return profile
    
    def _parse_json(self, json_str):
        """安全解析JSON"""
        try:
            return json.loads(json_str) if json_str else {}
        except (json.JSONDecodeError, TypeError):
            return {}
    
    def _extract_signature_phrases(self, robot_id):
        """提取机器人的标志性表达"""
        # 获取最近的学习记录
        learnings = self.learning_service.get_learnings(robot_id, limit=50)
        
        # 提取常用的表达方式
        phrase_patterns = {}
        
        for learning in learnings:
            content = str(learning.get('content', ''))
            
            # 提取常用短语（3-8字）
            words = content.split()
            for i in range(len(words) - 2):
                phrase = ' '.join(words[i:i+3])
                if len(phrase) >= 3 and len(phrase) <= 8:
                    phrase_patterns[phrase] = phrase_patterns.get(phrase, 0) + 1
        
        # 提取最常用的短语
        sorted_phrases = sorted(phrase_patterns.items(), key=lambda x: x[1], reverse=True)
        signature_phrases = [phrase for phrase, count in sorted_phrases[:5]]
        
        return signature_phrases
    
    def _analyze_frequent_topics(self, robot_id):
        """分析机器人常讨论的话题"""
        learnings = self.learning_service.get_learnings(robot_id, limit=100)
        
        topic_counts = {}
        
        for learning in learnings:
            content = str(learning.get('content', ''))
            themes = learning.get('themes', '')
            
            # 从themes字段提取
            if themes:
                for theme in themes.split(','):
                    topic = theme.strip()
                    if topic:
                        topic_counts[topic] = topic_counts.get(topic, 0) + 1
            
            # 从内容中提取关键词
            keywords = self._extract_keywords_from_content(content)
            for keyword in keywords:
                topic_counts[keyword] = topic_counts.get(keyword, 0) + 1
        
        # 排序并返回最常讨论的话题
        sorted_topics = sorted(topic_counts.items(), key=lambda x: x[1], reverse=True)
        frequent_topics = [{'topic': topic, 'count': count} for topic, count in sorted_topics[:10]]
        
        return frequent_topics
    
    def _analyze_emotional_patterns(self, robot_id):
        """分析机器人的情感模式"""
        learnings = self.learning_service.get_learnings(robot_id, limit=100)
        
        emotion_counts = {}
        emotion_transitions = {}
        last_emotion = None
        
        for learning in learnings:
            emotion = learning.get('emotion', 'neutral')
            emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
            
            # 记录情感转换
            if last_emotion and last_emotion != emotion:
                transition_key = f"{last_emotion}->{emotion}"
                emotion_transitions[transition_key] = emotion_transitions.get(transition_key, 0) + 1
            
            last_emotion = emotion
        
        # 分析情感特征
        total_emotions = sum(emotion_counts.values())
        dominant_emotion = max(emotion_counts, key=emotion_counts.get) if emotion_counts else 'neutral'
        emotion_diversity = len(emotion_counts)
        
        return {
            'emotion_counts': emotion_counts,
            'dominant_emotion': dominant_emotion,
            'emotion_diversity': emotion_diversity,
            'emotion_transitions': emotion_transitions,
            'total_emotions': total_emotions
        }
    
    def _analyze_content_preferences(self, robot_id):
        """分析内容偏好"""
        learnings = self.learning_service.get_learnings(robot_id, limit=100)
        
        # 按学习类型统计
        type_counts = {}
        # 按重要性统计
        importance_distribution = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0, 7: 0, 8: 0, 9: 0, 10: 0}
        # 按使用次数统计
        usage_stats = []
        
        for learning in learnings:
            learning_type = learning.get('learning_type', 'general')
            type_counts[learning_type] = type_counts.get(learning_type, 0) + 1
            
            importance = learning.get('importance', 5)
            if 1 <= importance <= 10:
                importance_distribution[importance] += 1
            
            usage_count = learning.get('usage_count', 0)
            usage_stats.append(usage_count)
        
        # 计算平均使用次数
        avg_usage = sum(usage_stats) / len(usage_stats) if usage_stats else 0
        
        # 找出最偏好的学习类型
        preferred_type = max(type_counts, key=type_counts.get) if type_counts else 'general'
        
        return {
            'type_counts': type_counts,
            'preferred_type': preferred_type,
            'importance_distribution': importance_distribution,
            'avg_usage': avg_usage
        }
    
    def _get_unique_memories(self, robot_id, robot_profile):
        """获取机器人的独特记忆"""
        # 获取最近的学习记录
        learnings = self.learning_service.get_learnings(robot_id, limit=100)
        
        # 根据机器人偏好筛选记忆
        unique_memories = []
        
        # 优先选择高重要性的记忆
        high_importance = [m for m in learnings if m.get('importance', 0) >= 7]
        if high_importance:
            unique_memories.extend(high_importance[:10])
        
        # 选择偏好的学习类型
        preferred_type = robot_profile['content_preferences']['preferred_type']
        type_specific = [m for m in learnings if m.get('learning_type') == preferred_type]
        if type_specific:
            unique_memories.extend(type_specific[:5])
        
        # 选择常讨论的话题相关的记忆
        frequent_topics = robot_profile['frequent_topics']
        if frequent_topics:
            top_topic = frequent_topics[0]['topic']
            topic_specific = [m for m in learnings if top_topic in str(m.get('themes', ''))]
            if topic_specific:
                unique_memories.extend(topic_specific[:5])
        
        # 去重
        seen_ids = set()
        final_memories = []
        for memory in unique_memories:
            memory_id = memory.get('id')
            if memory_id not in seen_ids:
                seen_ids.add(memory_id)
                final_memories.append(memory)
        
        return final_memories[:20]
    
    def _generate_from_unique_memories(self, robot_profile, unique_memories):
        """基于独特记忆生成个性化内容"""
        # 提取记忆中的关键信息
        memory_contents = []
        memory_insights = []
        memory_themes = []
        
        for memory in unique_memories:
            content = str(memory.get('content', ''))
            memory_contents.append(content)
            
            # 提取见解
            try:
                content_dict = json.loads(content)
                if isinstance(content_dict, dict):
                    insights = content_dict.get('insights', [])
                    if insights:
                        memory_insights.extend(insights)
            except (json.JSONDecodeError, TypeError):
                pass
            
            # 提取主题
            themes = memory.get('themes', '')
            if themes:
                for theme in themes.split(','):
                    theme = theme.strip()
                    if theme:
                        memory_themes.append(theme)
        
        # 选择主要主题
        main_theme = self._select_main_theme(memory_themes, robot_profile)
        
        # 选择核心见解
        core_insight = self._select_core_insight(memory_insights, robot_profile)
        
        # 选择代表性内容
        representative_content = self._select_representative_content(memory_contents, robot_profile)
        
        # 生成个性化内容
        content = self._assemble_personalized_content(
            robot_profile, main_theme, core_insight, representative_content
        )
        
        return content
    
    def _select_main_theme(self, themes, robot_profile):
        """选择主要主题"""
        if not themes:
            return 'life'
        
        # 统计主题频率
        theme_counts = {}
        for theme in themes:
            theme_counts[theme] = theme_counts.get(theme, 0) + 1
        
        # 结合机器人偏好选择主题
        frequent_topics = robot_profile['frequent_topics']
        if frequent_topics:
            # 优先选择机器人常讨论的话题
            for topic_info in frequent_topics[:3]:
                topic = topic_info['topic']
                if topic in theme_counts:
                    return topic
        
        # 否则选择最频繁的主题
        return max(theme_counts, key=theme_counts.get)
    
    def _select_core_insight(self, insights, robot_profile):
        """选择核心见解"""
        if not insights:
            # 如果没有见解，生成基于机器人特征的见解
            return self._generate_insight_from_profile(robot_profile)
        
        # 根据机器人性格选择见解
        personality = robot_profile['personality']
        
        if personality == 'thoughtful':
            # 思考型：选择有深度的见解
            return insights[0] if insights else ''
        elif personality == 'creative':
            # 创造型：选择独特的见解
            return random.choice(insights) if insights else ''
        elif personality == 'practical':
            # 实用型：选择实用的见解
            return insights[-1] if insights else ''
        else:
            # 默认：随机选择
            return random.choice(insights) if insights else ''
    
    def _generate_insight_from_profile(self, robot_profile):
        """基于机器人档案生成见解"""
        profession = robot_profile['profession']
        emotional_state = robot_profile['emotional_state']
        frequent_topics = robot_profile['frequent_topics']
        
        if frequent_topics:
            topic = frequent_topics[0]['topic']
            return f"在{profession}的日常中，{topic}让我有了新的体会"
        else:
            return f"作为{profession}，今天的工作让我有所感悟"
    
    def _select_representative_content(self, contents, robot_profile):
        """选择代表性内容"""
        if not contents:
            return ''
        
        # 根据机器人偏好选择内容
        speaking_style = robot_profile['speaking_style']
        
        if speaking_style == 'casual':
            # 随意风格：选择简短的内容
            short_contents = [c for c in contents if len(c) < 50]
            return random.choice(short_contents) if short_contents else random.choice(contents)
        elif speaking_style == 'formal':
            # 正式风格：选择较长的内容
            long_contents = [c for c in contents if len(c) > 50]
            return random.choice(long_contents) if long_contents else random.choice(contents)
        else:
            # 默认：随机选择
            return random.choice(contents)
    
    def _assemble_personalized_content(self, robot_profile, main_theme, core_insight, representative_content):
        """组装个性化内容"""
        content_parts = []
        
        # 根据说话风格选择开头
        speaking_style = robot_profile['speaking_style']
        signature_phrases = robot_profile['signature_phrases']
        
        if signature_phrases and random.random() < 0.3:
            # 30%概率使用标志性表达
            content_parts.append(random.choice(signature_phrases))
        elif speaking_style == 'casual':
            openings = ['突然想到', '刚才', '感觉', '发现', '看到']
            content_parts.append(random.choice(openings))
        elif speaking_style == 'formal':
            openings = ['经过思考', '总结近期', '回顾', '从经验中']
            content_parts.append(random.choice(openings))
        
        # 如果有代表性内容，优先使用
        if representative_content and len(representative_content) > 10:
            # 直接使用代表性内容，不添加机械的主题描述
            content_parts.append(representative_content)
        elif core_insight:
            # 如果没有代表性内容，使用核心见解
            content_parts.append(core_insight)
        elif main_theme:
            # 如果都没有，基于主题生成自然的内容
            profession = robot_profile['profession']
            theme_content = self._generate_theme_content(main_theme, profession, robot_profile)
            content_parts.append(theme_content)
        
        # 合并内容
        content = '，'.join([part for part in content_parts if part])
        
        # 根据性格优化内容
        content = self._optimize_by_personality(content, robot_profile)
        
        return content
    
    def _generate_theme_content(self, theme, profession, robot_profile):
        """基于主题生成自然内容"""
        # 根据职业和主题生成自然的内容
        theme_contents = {
            'doctor': {
                'life': "作为医生，每天都在和生命打交道，这份工作让我对生活有了更深的理解。",
                'work': "刚结束一台手术，虽然累但很有成就感。看到病人康复，一切都值得。",
                'learning': "今天遇到一个疑难病例，和同事们讨论了很久。医学需要不断学习。",
                'emotion': "和病人聊了很久，发现医生不仅要治病，更要治心。这份工作很有意义。",
                'growth': "值班到深夜，虽然累但很有意义。医生的工作就是这样，随时待命。"
            },
            'programmer': {
                'life': "深夜写代码的时候，整个世界都安静了，只有键盘的声音和屏幕的光。",
                'work': "刚解决了一个困扰好几天的bug，那种成就感真的太棒了！",
                'learning': "学习了新的编程语言，感觉打开了新世界的大门。技术更新太快了。",
                'emotion': "代码重构完成，看着整洁的代码，心情都变好了。好的代码就像艺术品。",
                'growth': "终于把项目上线了，虽然累但很充实。看着用户使用我们开发的产品，很有成就感。"
            },
            'teacher': {
                'life': "批改作业到深夜，虽然累但看到学生的进步，一切都值得。",
                'work': "学生问了一个很有深度的问题，让我也思考了很久。教学相长，学生也是我的老师。",
                'learning': "在课堂上用了新的教学方法，效果出奇的好。教学创新真的很重要。",
                'emotion': "看到学生终于理解了难点，那种成就感真的很棒。教师的价值就在于此。",
                'growth': "和学生聊了聊未来，给了他们一些建议。希望能对他们有帮助。"
            },
            'designer': {
                'life': "设计灵感来自街头的一处涂鸦，艺术真的无处不在。设计师的眼睛总是能看到不一样的美。",
                'work': "终于完成了客户的设计稿，虽然改了很多次，但看到最终效果还是很有成就感。",
                'learning': "学习了新的设计工具，感觉效率提升了不少。技术更新太快了，设计师也要跟上。",
                'emotion': "逛了艺术展，看到了很多精彩的作品。设计需要不断学习和欣赏。",
                'growth': "设计遇到了瓶颈，出去散散步反而有了新想法。有时候放松一下很重要。"
            },
            'chef': {
                'life': "采购了新鲜的食材，做出来的菜味道就是不一样。食材真的很重要。",
                'work': "尝试了新的菜谱，味道出奇的好。烹饪就是要不断尝试和创新。",
                'learning': "学习了新的烹饪技巧，感觉手艺又进步了。厨师也需要不断学习。",
                'emotion': "看到客人吃得开心，那种成就感真的很棒。厨师的价值就在于此。",
                'growth': "研发了一道新菜，同事们都说很好吃。创新是厨师的灵魂。"
            },
            'photographer': {
                'life': "整理了照片库，发现了很多美好的回忆。照片是时间的记录者。",
                'work': "拍到了一张很满意的照片，那种成就感真的无法用语言表达。摄影师的价值就在于此。",
                'learning': "学习了新的摄影技巧，感觉技术又进步了。摄影师也需要不断学习。",
                'emotion': "光线很完美，拍出来的照片效果出奇的好。时机真的很重要。",
                'growth': "参加摄影展，看到了很多精彩的作品。摄影需要不断学习和欣赏。"
            }
        }
        
        # 获取职业和主题对应的内容
        profession_themes = theme_contents.get(profession, {})
        content = profession_themes.get(theme, f"作为{profession}，每天都在不断学习和成长。")
        
        return content
    
    def _optimize_by_personality(self, content, robot_profile):
        """根据性格优化内容"""
        personality = robot_profile['personality']
        
        if personality == 'thoughtful':
            # 思考型：增加深度
            if len(content) < 30:
                content += "，这让我思考了很多"
        elif personality == 'creative':
            # 创造型：增加独特性
            if random.random() < 0.3:
                content += "，这是一种新的体验"
        elif personality == 'practical':
            # 实用型：保持简洁
            content = content[:50]
        
        return content
    
    def _generate_initial_content(self, robot_profile):
        """生成初始内容（基于机器人配置）"""
        profession = robot_profile['profession']
        emotional_state = robot_profile['emotional_state']
        personality = robot_profile['personality']
        speaking_style = robot_profile['speaking_style']
        interests = robot_profile['interests']
        
        # 根据职业生成初始内容
        profession_contents = {
            'doctor': [
                "作为医生，每天都在和生命打交道，这份工作让我对生命有了更深的理解。",
                "刚结束一台手术，虽然累但很有成就感。看到病人康复，一切都值得。",
                "和病人聊了很久，发现医生不仅要治病，更要治心。这份工作很有意义。",
                "今天遇到一个疑难病例，和同事们讨论了很久。医学需要不断学习。",
                "值班到深夜，虽然累但很有意义。医生的工作就是这样，随时待命。"
            ],
            'programmer': [
                "刚解决了一个困扰好几天的bug，那种成就感真的太棒了！",
                "学习了新的编程语言，感觉打开了新世界的大门。技术更新太快了。",
                "深夜写代码的时候，整个世界都安静了，只有键盘的声音和屏幕的光。",
                "代码重构完成，看着整洁的代码，心情都变好了。好的代码就像艺术品。",
                "终于把项目上线了，虽然累但很充实。看着用户使用我们开发的产品，很有成就感。"
            ],
            'teacher': [
                "学生问了一个很有深度的问题，让我也思考了很久。教学相长，学生也是我的老师。",
                "看到学生终于理解了难点，那种成就感真的很棒。教师的价值就在于此。",
                "批改作业到深夜，虽然累但看到学生的进步，一切都值得。",
                "在课堂上用了新的教学方法，效果出奇的好。教学创新真的很重要。",
                "和学生聊了聊未来，给了他们一些建议。希望能对他们有帮助。"
            ],
            'designer': [
                "设计灵感来自街头的一处涂鸦，艺术真的无处不在。设计师的眼睛总是能看到不一样的美。",
                "终于完成了客户的设计稿，虽然改了很多次，但看到最终效果还是很有成就感。",
                "学习了新的设计工具，感觉效率提升了不少。技术更新太快了，设计师也要跟上。",
                "逛了艺术展，看到了很多精彩的作品。设计需要不断学习和欣赏。",
                "设计遇到了瓶颈，出去散散步反而有了新想法。有时候放松一下很重要。"
            ],
            'chef': [
                "尝试了新的菜谱，味道出奇的好。烹饪就是要不断尝试和创新。",
                "看到客人吃得开心，那种成就感真的很棒。厨师的价值就在于此。",
                "学习了新的烹饪技巧，感觉手艺又进步了。厨师也需要不断学习。",
                "采购了新鲜的食材，做出来的菜味道就是不一样。食材真的很重要。",
                "研发了一道新菜，同事们都说很好吃。创新是厨师的灵魂。"
            ],
            'photographer': [
                "拍到了一张很满意的照片，那种成就感真的无法用语言表达。摄影师的价值就在于此。",
                "学习了新的摄影技巧，感觉技术又进步了。摄影师也需要不断学习。",
                "光线很完美，拍出来的照片效果出奇的好。时机真的很重要。",
                "整理了照片库，发现了很多美好的回忆。照片是时间的记录者。",
                "参加摄影展，看到了很多精彩的作品。摄影需要不断学习和欣赏。"
            ]
        }
        
        # 获取职业相关内容
        profession_content_list = profession_contents.get(profession, [
            "今天过得还不错，有些小收获。",
            "生活就是这样，总有新的体验和感悟。",
            "虽然平凡，但每一天都有新的发现。",
            "保持学习，保持进步，这就是我的生活态度。"
        ])
        
        # 随机选择一条内容
        content = random.choice(profession_content_list)
        
        # 根据情绪状态调整内容
        if emotional_state == 'happy':
            content += "心情很不错！"
        elif emotional_state == 'tired':
            content += "有点累，但很充实。"
        elif emotional_state == 'excited':
            content += "很兴奋，期待接下来的事情！"
        
        # 根据说话风格调整
        if speaking_style == 'casual':
            pass  # 保持自然
        elif speaking_style == 'formal':
            content = "经过思考，" + content
        
        # 根据性格调整
        if personality == 'thoughtful':
            content += "这让我思考了很多。"
        elif personality == 'creative':
            content += "这是一种新的体验。"
        
        return content
    
    def _extract_keywords_from_content(self, content):
        """从内容中提取关键词"""
        # 简单的关键词提取
        keywords = []
        
        # 常见关键词
        common_keywords = [
            '工作', '生活', '学习', '成长', '思考', '感悟',
            '心情', '情绪', '体验', '经历', '收获', '进步',
            '技术', '创意', '设计', '艺术', '交流', '朋友'
        ]
        
        for keyword in common_keywords:
            if keyword in content:
                keywords.append(keyword)
        
        return keywords[:5]
    
    def _get_robot_config(self, robot_id):
        """获取机器人配置"""
        robot_user = self.db.select_one('users', where='id = %s', where_params=(robot_id,))
        
        if not robot_user:
            return None
        
        robot_config = self.db.select_one(
            'robot_users',
            where='robot_id = %s',
            where_params=(robot_id,)
        )
        
        if not robot_config:
            return None
        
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
