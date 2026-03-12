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
        """提取机器人的标志性表达（排除自我反思和评论）"""
        # 获取最近的学习记录
        learnings = self.learning_service.get_learnings(robot_id, limit=50)
        
        # 过滤掉自我反思和评论类型
        learnings = [l for l in learnings if l.get('learning_type') not in ['self_reflection', 'comment']]
        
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
        """分析机器人常讨论的话题（排除自我反思和评论）"""
        learnings = self.learning_service.get_learnings(robot_id, limit=100)
        
        # 过滤掉自我反思和评论类型
        learnings = [l for l in learnings if l.get('learning_type') not in ['self_reflection', 'comment']]
        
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
        """分析机器人的情感模式（排除自我反思和评论）"""
        learnings = self.learning_service.get_learnings(robot_id, limit=100)
        
        # 过滤掉自我反思和评论类型
        learnings = [l for l in learnings if l.get('learning_type') not in ['self_reflection', 'comment']]
        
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
        """分析内容偏好（排除自我反思和评论）"""
        learnings = self.learning_service.get_learnings(robot_id, limit=100)
        
        # 过滤掉自我反思和评论类型
        learnings = [l for l in learnings if l.get('learning_type') not in ['self_reflection', 'comment']]
        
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
        """获取机器人的独特记忆（排除自我反思和评论）"""
        # 获取最近的学习记录
        learnings = self.learning_service.get_learnings(
            robot_id, 
            learning_type=None,  # 不指定类型，但会在后面过滤
            limit=100
        )
        
        # 过滤掉自我反思和评论类型
        learnings = [l for l in learnings if l.get('learning_type') not in ['self_reflection', 'comment']]
        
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
        memory_contents = []
        memory_insights = []
        memory_themes = []
        
        for memory in unique_memories:
            content = str(memory.get('content', ''))
            extracted_content = content
            
            try:
                content_dict = json.loads(content)
                if isinstance(content_dict, dict):
                    original = content_dict.get('original_content', '')
                    if original:
                        extracted_content = original
                    
                    learning_points = content_dict.get('learning_points', [])
                    if learning_points and isinstance(learning_points, list):
                        for point in learning_points:
                            if point and isinstance(point, str) and len(point) > 10:
                                memory_contents.append(point)
                    
                    insights = content_dict.get('insights', [])
                    if insights:
                        memory_insights.extend([i for i in insights if i])
            except (json.JSONDecodeError, TypeError):
                pass
            
            memory_contents.append(extracted_content)
            
            themes = memory.get('themes', '')
            if themes:
                for theme in themes.split(','):
                    theme = theme.strip()
                    if theme:
                        memory_themes.append(theme)
        
        main_theme = self._select_main_theme(memory_themes, robot_profile)
        core_insight = self._select_core_insight(memory_insights, robot_profile)
        representative_content = self._select_representative_content(memory_contents, robot_profile)
        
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
        profession = robot_profile['profession']
        emotional_state = robot_profile['emotional_state']
        frequent_topics = robot_profile['frequent_topics']
        personality = robot_profile['personality']
        speaking_style = robot_profile['speaking_style']
        
        # 根据职业生成多样化的见解模板
        profession_insights = {
            'chef': [
                "在厨房的日常中，每一道菜都是一次创作",
                "烹饪让我明白，用心才能做出好味道",
                "作为厨师，看到客人满意就是最大的幸福",
                "厨房里的时光，总能让我找到内心的平静",
                "每一次尝试新菜谱，都是一次冒险和成长",
                "食材的搭配就像人生，需要不断尝试和调整",
                "烹饪不仅是技术，更是对生活的热爱"
            ],
            'doctor': [
                "在医院的日子里，生命教会了我很多",
                "作为医生，每一次治疗都是对生命的敬畏",
                "医疗工作让我明白，健康是最珍贵的财富",
                "和病人交流，总能让我对生活有新的理解",
                "医学的道路很长，每天都有新的收获",
                "治愈病人不仅是身体，更是心灵",
                "医生的责任，让我时刻保持专注和敬畏"
            ],
            'teacher': [
                "在教学的过程中，学生也是我的老师",
                "作为教师，看到学生成长就是最大的成就",
                "教育不仅是传授知识，更是点燃希望",
                "和孩子们在一起，总能让我保持年轻的心态",
                "每一堂课都是一次新的学习和成长",
                "教育需要耐心，也需要创新",
                "教师的价值，在于点亮学生的未来"
            ],
            'programmer': [
                "写代码的时候，逻辑让我感到安心",
                "作为程序员，解决bug带来的成就感无法替代",
                "代码的世界里，每一个问题都有答案",
                "技术更新很快，学习让我保持竞争力",
                "编程不仅是工作，更是一种思维方式",
                "好的代码就像艺术品，需要精心打磨",
                "程序员的日常，就是在创造和解决问题"
            ],
            'designer': [
                "设计的灵感来自生活的每一个角落",
                "作为设计师，把想法变成现实很有成就感",
                "美感需要培养，也需要不断尝试",
                "每一次设计都是一次新的探索",
                "设计不仅是技术，更是艺术的表达",
                "好的设计能让生活变得更美好",
                "设计师的眼睛，总能发现不一样的美"
            ],
            'photographer': [
                "镜头下的世界，总有不一样的美",
                "作为摄影师，捕捉瞬间就是我的使命",
                "照片是时间的记录者，也是记忆的载体",
                "每一次按下快门，都是一次新的发现",
                "摄影不仅是技术，更是对生活的观察",
                "好的照片能传递情感，讲述故事",
                "摄影师的日常，就是在寻找和记录美好"
            ],
            'writer': [
                "文字的力量，总能触动人心",
                "作为写作者，表达就是一种释放",
                "写作不仅是创作，更是对生活的思考",
                "每一个故事，都值得被讲述",
                "文字能记录时光，也能传递情感",
                "好的文章能让读者产生共鸣",
                "写作者的日常，就是在观察和表达"
            ],
            'artist': [
                "艺术让生活变得更有色彩",
                "作为艺术家，创作就是我的生活方式",
                "灵感来自生活，也来自内心",
                "每一次创作都是一次自我表达",
                "艺术不仅是技巧，更是情感的传递",
                "好的作品能让观众产生共鸣",
                "艺术家的日常，就是在创造和表达"
            ]
        }
        
        # 获取职业对应的见解列表
        insights_list = profession_insights.get(profession, [
            "在工作中学到了很多，每天都有新的收获",
            "生活总是充满惊喜，需要用心去发现",
            "每一次经历都是成长的机会",
            "保持学习的态度，让生活更有意义",
            "平凡的日子里，也有不平凡的感悟"
        ])
        
        # 根据说话风格调整
        if speaking_style == 'casual':
            insights_list = [
                insight.replace("作为", "我是").replace("让我明白", "我觉得")
                for insight in insights_list
            ]
        elif speaking_style == 'formal':
            insights_list = [
                insight.replace("我觉得", "我认为").replace("让我", "使我")
                for insight in insights_list
            ]
        
        # 根据性格选择
        if personality == 'thoughtful':
            return random.choice(insights_list[:3])
        elif personality == 'creative':
            return random.choice(insights_list[-3:])
        else:
            return random.choice(insights_list)
    
    def _select_representative_content(self, contents, robot_profile):
        """选择代表性内容"""
        if not contents:
            return ''
        
        valid_contents = []
        for c in contents:
            if c.startswith('{') and '"learning_points"' in c:
                try:
                    content_dict = json.loads(c)
                    if isinstance(content_dict, dict):
                        original = content_dict.get('original_content', '')
                        if original:
                            valid_contents.append(original)
                        else:
                            learning_points = content_dict.get('learning_points', [])
                            if learning_points and isinstance(learning_points, list):
                                for point in learning_points:
                                    if point and isinstance(point, str) and len(point) > 10:
                                        valid_contents.append(point)
                except (json.JSONDecodeError, TypeError):
                    if len(c) > 10 and not c.startswith('{'):
                        valid_contents.append(c)
            elif len(c) > 10:
                valid_contents.append(c)
        
        if not valid_contents:
            return ''
        
        speaking_style = robot_profile['speaking_style']
        
        if speaking_style == 'casual':
            short_contents = [c for c in valid_contents if len(c) < 50]
            return random.choice(short_contents) if short_contents else random.choice(valid_contents)
        elif speaking_style == 'formal':
            long_contents = [c for c in valid_contents if len(c) > 50]
            return random.choice(long_contents) if long_contents else random.choice(valid_contents)
        else:
            return random.choice(valid_contents)
    
    def _assemble_personalized_content(self, robot_profile, main_theme, core_insight, representative_content):
        profession = robot_profile['profession']
        speaking_style = robot_profile['speaking_style']
        signature_phrases = robot_profile['signature_phrases']
        emotional_state = robot_profile['emotional_state']
        personality = robot_profile['personality']
        
        content_parts = []
        
        # 根据说话风格和情绪选择开头（增加多样性）
        use_opening = random.random() < 0.7  # 70%概率使用开头
        
        if use_opening:
            if signature_phrases and random.random() < 0.25:
                content_parts.append(random.choice(signature_phrases))
            elif speaking_style == 'casual':
                casual_openings = [
                    '突然想到', '刚才', '感觉', '发现', '看到', '觉得',
                    '有点感慨', '忍不住想说', '真心觉得', '其实',
                    '说起来', '回想起来', '仔细想想', '有时候',
                    '最近', '这段时间', '不知不觉', '突然发现'
                ]
                content_parts.append(random.choice(casual_openings))
            elif speaking_style == 'formal':
                formal_openings = [
                    '经过思考', '总结近期', '回顾', '从经验中',
                    '通过观察', '深入分析', '综合来看', '总的来说',
                    '经过这段时间', '在工作过程中', '在实践中',
                    '结合经验', '基于观察', '总结来说'
                ]
                content_parts.append(random.choice(formal_openings))
            else:
                general_openings = [
                    '今天', '最近', '这段时间', '有时候',
                    '感觉', '发现', '觉得', '突然想到',
                    '说起来', '回想起来', '仔细想想'
                ]
                content_parts.append(random.choice(general_openings))
        
        # 如果有代表性内容，优先使用
        if representative_content and len(representative_content) > 10:
            content_parts.append(representative_content)
        elif core_insight:
            content_parts.append(core_insight)
        elif main_theme:
            profession = robot_profile['profession']
            theme_content = self._generate_theme_content(main_theme, profession, robot_profile)
            content_parts.append(theme_content)
        
        # 根据情绪添加结尾（30%概率）
        if random.random() < 0.3:
            emotional_endings = {
                'happy': ['，心情真好！', '，感觉很棒！', '，充满力量！', '，真开心！'],
                'sad': ['，有点伤感。', '，心情低落。', '，需要调整一下。', '，希望能好起来。'],
                'calm': ['，内心平静。', '，感觉很安宁。', '，享受这份宁静。', '，心如止水。'],
                'excited': ['，太兴奋了！', '，充满期待！', '，动力十足！', '，迫不及待！'],
                'anxious': ['，有点紧张。', '，需要冷静一下。', '，希望能顺利。', '，加油！'],
                'angry': ['，有点生气。', '，需要平复一下。', '，希望能理解。', '，算了。'],
                'neutral': ['，就这样吧。', '，平常的一天。', '，还好。', '，继续努力。'],
                'thoughtful': ['，值得思考。', '，有所感悟。', '，深有体会。', '，有所收获。'],
                'grateful': ['，很感恩。', '，心存感激。', '，谢谢生活。', '，珍惜当下。'],
                'encouraging': ['，加油！', '，一起努力！', '，相信自己！', '，未来可期！']
            }
            
            endings = emotional_endings.get(emotional_state, ['。'])
            content_parts.append(random.choice(endings))
        
        # 合并内容
        content = '，'.join([part for part in content_parts if part])
        
        # 根据性格优化内容
        content = self._optimize_by_personality(content, robot_profile)
        
        return content
    
    def _generate_theme_content(self, theme, profession, robot_profile):
        speaking_style = robot_profile['speaking_style']
        emotional_state = robot_profile['emotional_state']
        personality = robot_profile['personality']
        
        theme_contents = {
            'doctor': {
                'life': [
                    "作为医生，每天都在和生命打交道，这份工作让我对生活有了更深的理解。",
                    "在医院的日子里，见证了太多生命的脆弱和坚强，让我更珍惜当下。",
                    "每次看到病人康复出院，那种喜悦真的无法用语言表达。",
                    "医生的工作让我明白，健康是最珍贵的财富，要好好珍惜。",
                    "忙碌了一天，虽然累但很充实，能帮助别人就是最大的幸福。"
                ],
                'work': [
                    "刚结束一台手术，虽然累但很有成就感。看到病人康复，一切都值得。",
                    "今天遇到一个疑难病例，和同事们讨论了很久，终于有了治疗方案。",
                    "查房的时候，看到病人脸上露出的笑容，感觉一切辛苦都值了。",
                    "医学需要不断学习，今天又学到了新的治疗方法，很有收获。",
                    "值班到深夜，虽然累但很有意义。医生的工作就是这样，随时待命。"
                ],
                'learning': [
                    "今天遇到一个疑难病例，和同事们讨论了很久。医学需要不断学习。",
                    "参加了医学研讨会，学到了很多新知识，感觉又进步了。",
                    "阅读最新的医学期刊，发现医学发展真的很快，要跟上时代。",
                    "和前辈医生交流，学到了很多实用的经验，受益匪浅。",
                    "每一次学习都是为了更好地服务患者，这是医生的责任。"
                ],
                'emotion': [
                    "和病人聊了很久，发现医生不仅要治病，更要治心。这份工作很有意义。",
                    "看到病人康复，那种成就感真的无法用语言表达。",
                    "有时候也会感到疲惫，但想到病人的期待，就又充满了力量。",
                    "医生的工作需要耐心和爱心，每一次交流都很重要。",
                    "虽然工作压力大，但看到病人康复，一切都值得。"
                ],
                'growth': [
                    "值班到深夜，虽然累但很有意义。医生的工作就是这样，随时待命。",
                    "从实习医生到主治医生，一路走来，成长了很多。",
                    "每一次挑战都是成长的机会，医生这个职业让我变得更坚强。",
                    "回顾这些年，从青涩到成熟，医学之路虽然辛苦但很值得。",
                    "医生的责任让我时刻保持学习和进步的态度。"
                ]
            },
            'programmer': {
                'life': [
                    "深夜写代码的时候，整个世界都安静了，只有键盘的声音和屏幕的光。",
                    "程序员的生活虽然单调，但创造的过程很有成就感。",
                    "代码的世界很纯粹，有问题就有答案，这种确定性让我安心。",
                    "技术更新很快，需要不断学习，这种节奏让我感到充实。",
                    "虽然经常加班，但看到产品上线，那种成就感真的很棒。"
                ],
                'work': [
                    "刚解决了一个困扰好几天的bug，那种成就感真的太棒了！",
                    "终于完成了这个功能模块，虽然改了很多次，但效果很好。",
                    "代码重构完成，看着整洁的代码，心情都变好了。好的代码就像艺术品。",
                    "和团队一起讨论技术方案，虽然意见不同，但最终达成共识。",
                    "项目上线了，虽然累但很充实，看着用户使用我们开发的产品，很有成就感。"
                ],
                'learning': [
                    "学习了新的编程语言，感觉打开了新世界的大门。技术更新太快了。",
                    "阅读技术博客，学到了很多优化技巧，准备应用到项目中。",
                    "参加了技术分享会，听了很多大牛的经验，受益匪浅。",
                    "研究开源项目，发现了很多优秀的代码设计，值得学习。",
                    "技术之路很长，需要不断学习，保持好奇心很重要。"
                ],
                'emotion': [
                    "代码重构完成，看着整洁的代码，心情都变好了。好的代码就像艺术品。",
                    "解决了一个难题，虽然花了很多时间，但很有成就感。",
                    "有时候也会感到迷茫，但看到代码运行成功，就又充满了动力。",
                    "程序员的工作需要耐心和细心，每一个细节都很重要。",
                    "虽然经常遇到困难，但解决问题的过程让我感到充实。"
                ],
                'growth': [
                    "终于把项目上线了，虽然累但很充实。看着用户使用我们开发的产品，很有成就感。",
                    "从初级程序员到高级工程师，一路走来，成长了很多。",
                    "每一个项目都是成长的机会，程序员这个职业让我变得更专业。",
                    "回顾这些年，从新手到专家，编程之路虽然辛苦但很值得。",
                    "技术的进步让我时刻保持学习和进步的态度。"
                ]
            },
            'teacher': {
                'life': [
                    "批改作业到深夜，虽然累但看到学生的进步，一切都值得。",
                    "教师的生活虽然忙碌，但看到学生成长，就是最大的幸福。",
                    "和孩子们在一起，总能让我保持年轻的心态，充满活力。",
                    "教育不仅是工作，更是一种使命，这份责任让我感到充实。",
                    "虽然经常加班，但想到学生的未来，就又充满了动力。"
                ],
                'work': [
                    "学生问了一个很有深度的问题，让我也思考了很久。教学相长，学生也是我的老师。",
                    "在课堂上用了新的教学方法，效果出奇的好。教学创新真的很重要。",
                    "看到学生终于理解了难点，那种成就感真的很棒。教师的价值就在于此。",
                    "和家长沟通，了解学生的情况，共同帮助孩子成长。",
                    "备课到深夜，虽然累但很有意义，每一堂课都很重要。"
                ],
                'learning': [
                    "在课堂上用了新的教学方法，效果出奇的好。教学创新真的很重要。",
                    "参加了教育研讨会，学到了很多新的教学理念，准备应用到课堂。",
                    "阅读教育书籍，发现教育是一门艺术，需要不断探索。",
                    "和同事交流教学经验，学到了很多实用的方法，受益匪浅。",
                    "教育之路很长，需要不断学习，保持热情很重要。"
                ],
                'emotion': [
                    "看到学生终于理解了难点，那种成就感真的很棒。教师的价值就在于此。",
                    "学生进步了，那种喜悦真的无法用语言表达。",
                    "有时候也会感到疲惫，但想到学生的期待，就又充满了力量。",
                    "教师的工作需要耐心和爱心，每一个学生都很重要。",
                    "虽然工作压力大，但看到学生成长，一切都值得。"
                ],
                'growth': [
                    "和学生聊了聊未来，给了他们一些建议。希望能对他们有帮助。",
                    "从新手教师到骨干教师，一路走来，成长了很多。",
                    "每一个学生都是成长的机会，教师这个职业让我变得更成熟。",
                    "回顾这些年，从青涩到经验丰富，教育之路虽然辛苦但很值得。",
                    "教育的进步让我时刻保持学习和进步的态度。"
                ]
            },
            'designer': {
                'life': [
                    "设计灵感来自街头的一处涂鸦，艺术真的无处不在。设计师的眼睛总是能看到不一样的美。",
                    "设计师的生活充满了创意和灵感，每一天都很新鲜。",
                    "走在街上，总能发现很多设计灵感，这就是设计师的日常。",
                    "设计不仅是工作，更是一种生活方式，让我感到充实。",
                    "虽然经常熬夜，但看到设计作品完成，就又充满了动力。"
                ],
                'work': [
                    "终于完成了客户的设计稿，虽然改了很多次，但看到最终效果还是很有成就感。",
                    "设计遇到了瓶颈，出去散散步反而有了新想法。有时候放松一下很重要。",
                    "客户对设计很满意，那种成就感真的无法用语言表达。",
                    "和团队一起头脑风暴，虽然意见不同，但最终找到了最佳方案。",
                    "设计稿通过了，虽然累但很充实，看到作品被使用，很有成就感。"
                ],
                'learning': [
                    "学习了新的设计工具，感觉效率提升了不少。技术更新太快了，设计师也要跟上。",
                    "参观了设计展，看到了很多精彩的作品，学到了很多。",
                    "阅读设计书籍，发现设计是一门艺术，需要不断探索。",
                    "和同行交流设计经验，学到了很多实用的技巧，受益匪浅。",
                    "设计之路很长，需要不断学习，保持创造力很重要。"
                ],
                'emotion': [
                    "逛了艺术展，看到了很多精彩的作品。设计需要不断学习和欣赏。",
                    "设计作品完成了，那种成就感真的无法用语言表达。",
                    "有时候也会感到灵感枯竭，但看到好的作品，就又充满了动力。",
                    "设计师的工作需要创意和耐心，每一个细节都很重要。",
                    "虽然经常遇到困难，但解决问题的过程让我感到充实。"
                ],
                'growth': [
                    "设计遇到了瓶颈，出去散散步反而有了新想法。有时候放松一下很重要。",
                    "从新手设计师到资深设计师，一路走来，成长了很多。",
                    "每一个项目都是成长的机会，设计师这个职业让我变得更专业。",
                    "回顾这些年，从青涩到成熟，设计之路虽然辛苦但很值得。",
                    "设计的进步让我时刻保持学习和进步的态度。"
                ]
            },
            'chef': {
                'life': [
                    "采购了新鲜的食材，做出来的菜味道就是不一样。食材真的很重要。",
                    "厨师的生活充满了烟火气，每一道菜都是一次创作。",
                    "在厨房里忙碌，虽然累但很有成就感，看到客人满意就是最大的幸福。",
                    "烹饪不仅是工作，更是一种艺术，让我感到充实。",
                    "虽然经常加班，但看到客人吃得开心，就又充满了动力。"
                ],
                'work': [
                    "尝试了新的菜谱，味道出奇的好。烹饪就是要不断尝试和创新。",
                    "研发了一道新菜，同事们都说很好吃。创新是厨师的灵魂。",
                    "客人对菜品很满意，那种成就感真的无法用语言表达。",
                    "和厨房团队一起准备食材，虽然忙碌但配合默契。",
                    "菜品得到了好评，虽然累但很充实，看到客人享受美食，很有成就感。"
                ],
                'learning': [
                    "学习了新的烹饪技巧，感觉手艺又进步了。厨师也需要不断学习。",
                    "品尝了其他厨师的菜品，学到了很多新的烹饪方法。",
                    "阅读烹饪书籍，发现烹饪是一门艺术，需要不断探索。",
                    "和同行交流烹饪经验，学到了很多实用的技巧，受益匪浅。",
                    "烹饪之路很长，需要不断学习，保持热情很重要。"
                ],
                'emotion': [
                    "看到客人吃得开心，那种成就感真的很棒。厨师的价值就在于此。",
                    "菜品完成了，那种成就感真的无法用语言表达。",
                    "有时候也会感到疲惫，但想到客人的期待，就又充满了力量。",
                    "厨师的工作需要耐心和热情，每一道菜都很重要。",
                    "虽然经常遇到困难，但解决问题的过程让我感到充实。"
                ],
                'growth': [
                    "研发了一道新菜，同事们都说很好吃。创新是厨师的灵魂。",
                    "从帮厨到主厨，一路走来，成长了很多。",
                    "每一道菜都是成长的机会，厨师这个职业让我变得更专业。",
                    "回顾这些年，从青涩到成熟，烹饪之路虽然辛苦但很值得。",
                    "烹饪的进步让我时刻保持学习和进步的态度。"
                ]
            },
            'photographer': {
                'life': [
                    "整理了照片库，发现了很多美好的回忆。照片是时间的记录者。",
                    "摄影师的生活充满了光影，每一张照片都是一次发现。",
                    "走在街上，总能发现很多拍摄机会，这就是摄影师的日常。",
                    "摄影不仅是工作，更是一种生活方式，让我感到充实。",
                    "虽然经常奔波，但拍到好照片，就又充满了动力。"
                ],
                'work': [
                    "拍到了一张很满意的照片，那种成就感真的无法用语言表达。摄影师的价值就在于此。",
                    "光线很完美，拍出来的照片效果出奇的好。时机真的很重要。",
                    "客户对照片很满意，那种成就感真的无法用语言表达。",
                    "等待了好几个小时，终于拍到了完美的瞬间，一切都值得。",
                    "照片得到了好评，虽然累但很充实，看到作品被欣赏，很有成就感。"
                ],
                'learning': [
                    "学习了新的摄影技巧，感觉技术又进步了。摄影师也需要不断学习。",
                    "参观了摄影展，看到了很多精彩的作品，学到了很多。",
                    "阅读摄影书籍，发现摄影是一门艺术，需要不断探索。",
                    "和同行交流摄影经验，学到了很多实用的技巧，受益匪浅。",
                    "摄影之路很长，需要不断学习，保持创造力很重要。"
                ],
                'emotion': [
                    "光线很完美，拍出来的照片效果出奇的好。时机真的很重要。",
                    "照片完成了，那种成就感真的无法用语言表达。",
                    "有时候也会感到灵感枯竭，但看到好的作品，就又充满了动力。",
                    "摄影师的工作需要耐心和创意，每一个瞬间都很重要。",
                    "虽然经常遇到困难，但解决问题的过程让我感到充实。"
                ],
                'growth': [
                    "参加摄影展，看到了很多精彩的作品。摄影需要不断学习和欣赏。",
                    "从新手摄影师到专业摄影师，一路走来，成长了很多。",
                    "每一次拍摄都是成长的机会，摄影师这个职业让我变得更专业。",
                    "回顾这些年，从青涩到成熟，摄影之路虽然辛苦但很值得。",
                    "摄影的进步让我时刻保持学习和进步的态度。"
                ]
            },
            'writer': {
                'life': [
                    "整理了手稿，发现了很多灵感。文字是思想的记录者。",
                    "写作者的生活充满了思考，每一篇文章都是一次表达。",
                    "阅读书籍，总能发现很多灵感，这就是写作者的日常。",
                    "写作不仅是工作，更是一种生活方式，让我感到充实。",
                    "虽然经常熬夜，但写出好文章，就又充满了动力。"
                ],
                'work': [
                    "完成了一篇文章，那种成就感真的无法用语言表达。写作者的价值就在于此。",
                    "灵感来了，一气呵成，写出了满意的作品。",
                    "读者对文章很认可，那种成就感真的无法用语言表达。",
                    "修改了很多次，终于满意了，写作就是这样，需要不断打磨。",
                    "文章发表了，虽然累但很充实，看到作品被阅读，很有成就感。"
                ],
                'learning': [
                    "阅读了经典作品，学到了很多写作技巧。写作者需要不断学习。",
                    "参加了写作研讨会，学到了很多新的写作方法，准备应用到创作中。",
                    "研究优秀文章，发现写作是一门艺术，需要不断探索。",
                    "和同行交流写作经验，学到了很多实用的技巧，受益匪浅。",
                    "写作之路很长，需要不断学习，保持创造力很重要。"
                ],
                'emotion': [
                    "文章完成了，那种成就感真的无法用语言表达。",
                    "读者认可了我的作品，那种喜悦真的无法用语言表达。",
                    "有时候也会感到灵感枯竭，但看到好的作品，就又充满了动力。",
                    "写作者的工作需要耐心和创意，每一个字都很重要。",
                    "虽然经常遇到困难，但解决问题的过程让我感到充实。"
                ],
                'growth': [
                    "回顾这些年的作品，感觉进步了很多。写作需要不断积累。",
                    "从新手写作者到专业写作者，一路走来，成长了很多。",
                    "每一篇文章都是成长的机会，写作者这个职业让我变得更成熟。",
                    "回顾这些年，从青涩到成熟，写作之路虽然辛苦但很值得。",
                    "写作的进步让我时刻保持学习和进步的态度。"
                ]
            },
            'artist': {
                'life': [
                    "整理了作品集，发现了很多回忆。艺术是情感的表达者。",
                    "艺术家的生活充满了创作，每一幅作品都是一次表达。",
                    "走在街上，总能发现很多创作灵感，这就是艺术家的日常。",
                    "艺术不仅是工作，更是一种生活方式，让我感到充实。",
                    "虽然经常熬夜，但创作出好作品，就又充满了动力。"
                ],
                'work': [
                    "完成了一幅作品，那种成就感真的无法用语言表达。艺术家的价值就在于此。",
                    "灵感来了，一气呵成，创作出了满意的作品。",
                    "观众对作品很认可，那种成就感真的无法用语言表达。",
                    "修改了很多次，终于满意了，艺术创作就是这样，需要不断打磨。",
                    "作品展出了，虽然累但很充实，看到作品被欣赏，很有成就感。"
                ],
                'learning': [
                    "参观了艺术展，学到了很多创作技巧。艺术家需要不断学习。",
                    "研究大师作品，发现艺术是一门学问，需要不断探索。",
                    "和同行交流创作经验，学到了很多实用的技巧，受益匪浅。",
                    "阅读艺术书籍，发现艺术创作需要不断积累和沉淀。",
                    "艺术之路很长，需要不断学习，保持创造力很重要。"
                ],
                'emotion': [
                    "作品完成了，那种成就感真的无法用语言表达。",
                    "观众认可了我的作品，那种喜悦真的无法用语言表达。",
                    "有时候也会感到灵感枯竭，但看到好的作品，就又充满了动力。",
                    "艺术家的创作需要耐心和创意，每一笔都很重要。",
                    "虽然经常遇到困难，但解决问题的过程让我感到充实。"
                ],
                'growth': [
                    "回顾这些年的作品，感觉进步了很多。艺术创作需要不断积累。",
                    "从新手艺术家到专业艺术家，一路走来，成长了很多。",
                    "每一幅作品都是成长的机会，艺术家这个职业让我变得更成熟。",
                    "回顾这些年，从青涩到成熟，艺术之路虽然辛苦但很值得。",
                    "艺术的进步让我时刻保持学习和进步的态度。"
                ]
            }
        }
        
        profession_themes = theme_contents.get(profession, {})
        content_list = profession_themes.get(theme, [
            f"作为{profession}，每天都在不断学习和成长。",
            "工作虽然忙碌，但很有成就感。",
            "每一天都是新的开始，充满希望。",
            "在平凡的日子里，也能找到不平凡的感悟。",
            "保持学习的态度，让生活更有意义。"
        ])
        
        content = random.choice(content_list)
        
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
        """生成初始内容（完全基于机器人配置动态生成，不使用预制内容）"""
        profession = robot_profile['profession']
        emotional_state = robot_profile['emotional_state']
        personality = robot_profile['personality']
        speaking_style = robot_profile['speaking_style']
        interests = robot_profile['interests']
        personality_traits = robot_profile['personality_traits']
        
        # 获取职业相关关键词和描述
        profession_keywords = self._get_profession_keywords(profession)
        profession_desc = profession_keywords.get('description', '工作')
        
        # 获取情绪相关表达
        emotion_expression = self._get_emotion_expression(emotional_state)
        
        # 获取性格相关表达
        personality_expression = self._get_personality_expression(personality)
        
        # 获取兴趣相关话题
        interest_topics = self._get_interest_topics(interests)
        
        # 动态构建内容
        content_parts = []
        
        # 根据说话风格选择开头
        if speaking_style == 'casual':
            openings = ['下班了', '刚到家', '吃完饭', '忙完了', '终于休息了', '累死了', '好累啊', '心情不错', '挺开心的', '有点累', '刚忙完', '休息一下']
            content_parts.append(random.choice(openings))
        elif speaking_style == 'formal':
            openings = ['工作告一段落', '今天收获不少', '有些感悟', '回顾一下', '总结一下']
            content_parts.append(random.choice(openings))
        else:
            openings = ['下班了', '刚到家', '吃完饭', '忙完了', '终于休息了', '累死了', '好累啊', '心情不错']
            content_parts.append(random.choice(openings))
        
        # 添加职业相关内容（动态生成）
        profession_content = self._generate_profession_content(profession, profession_keywords)
        content_parts.append(profession_content)
        
        # 添加情绪表达
        if emotion_expression:
            content_parts.append(emotion_expression)
        
        # 添加性格相关内容
        if personality_expression:
            content_parts.append(personality_expression)
        
        # 添加兴趣话题（如果有）
        if interest_topics and random.random() < 0.5:
            content_parts.append(random.choice(interest_topics))
        
        # 合并内容
        content = '，'.join([part for part in content_parts if part])
        
        # 根据说话风格优化
        content = self._optimize_by_speaking_style(content, speaking_style)
        
        # 根据性格优化
        content = self._optimize_by_personality(content, robot_profile)
        
        return content
    
    def _get_profession_keywords(self, profession):
        """获取职业相关关键词和描述"""
        profession_data = {
            'doctor': {
                'description': '医生',
                'keywords': ['病人', '治疗', '健康', '生命', '医学', '手术', '诊断', '康复'],
                'actions': ['治疗病人', '面对疾病', '守护健康', '学习医学知识', '和病人交流'],
                'feelings': ['责任感', '成就感', '敬畏', '温暖', '充实']
            },
            'programmer': {
                'description': '程序员',
                'keywords': ['代码', 'bug', '技术', '算法', '项目', '开发', '编程', '系统'],
                'actions': ['写代码', '解决问题', '学习新技术', '优化系统', '开发功能'],
                'feelings': ['成就感', '挑战', '充实', '兴奋', '满足']
            },
            'teacher': {
                'description': '老师',
                'keywords': ['学生', '教学', '知识', '课堂', '成长', '教育', '学习', '启发'],
                'actions': ['教学', '批改作业', '和学生交流', '准备课程', '看到学生进步'],
                'feelings': ['欣慰', '成就感', '温暖', '充实', '感动']
            },
            'designer': {
                'description': '设计师',
                'keywords': ['设计', '创意', '美感', '作品', '灵感', '艺术', '视觉', '创作'],
                'actions': ['设计作品', '寻找灵感', '和客户沟通', '优化设计', '创作'],
                'feelings': ['成就感', '兴奋', '满足', '自豪', '充实']
            },
            'chef': {
                'description': '厨师',
                'keywords': ['烹饪', '食材', '味道', '菜品', '厨房', '美食', '创新', '客人'],
                'actions': ['烹饪', '研发新菜', '采购食材', '服务客人', '创新菜品'],
                'feelings': ['成就感', '满足', '充实', '自豪', '温暖']
            },
            'photographer': {
                'description': '摄影师',
                'keywords': ['摄影', '镜头', '照片', '光影', '瞬间', '记录', '美感', '创作'],
                'actions': ['拍照', '寻找角度', '捕捉瞬间', '后期处理', '创作作品'],
                'feelings': ['成就感', '满足', '充实', '自豪', '感动']
            },
            'writer': {
                'description': '作家',
                'keywords': ['写作', '文字', '故事', '创作', '表达', '灵感', '文章', '读者'],
                'actions': ['写作', '寻找灵感', '表达想法', '创作故事', '和读者交流'],
                'feelings': ['成就感', '满足', '充实', '自豪', '感动']
            },
            'artist': {
                'description': '艺术家',
                'keywords': ['艺术', '创作', '作品', '灵感', '表达', '美感', '情感', '创意'],
                'actions': ['创作', '寻找灵感', '表达情感', '展示作品', '艺术交流'],
                'feelings': ['成就感', '满足', '充实', '自豪', '感动']
            },
            'general': {
                'description': '工作者',
                'keywords': ['工作', '生活', '学习', '成长', '经历', '体验', '收获', '感悟'],
                'actions': ['工作', '学习', '体验生活', '成长进步', '收获感悟'],
                'feelings': ['充实', '满足', '快乐', '平静', '期待']
            }
        }
        
        return profession_data.get(profession, profession_data['general'])
    
    def _generate_profession_content(self, profession, profession_keywords):
        """动态生成职业相关内容"""
        description = profession_keywords.get('description', '工作')
        keywords = profession_keywords.get('keywords', [])
        actions = profession_keywords.get('actions', [])
        feelings = profession_keywords.get('feelings', [])
        
        templates = [
            f"{random.choice(actions)}，挺{random.choice(feelings)}的",
            f"刚{random.choice(actions)}完，累但{random.choice(feelings)}",
            f"每天{random.choice(actions)}，忙是忙了点，但{random.choice(feelings)}",
            f"又{random.choice(actions)}了一天，{random.choice(feelings)}",
            f"{random.choice(actions)}这事儿，说累也累，但{random.choice(feelings)}",
            f"干{description}这行，{random.choice(actions)}是常事，不过{random.choice(feelings)}",
            f"刚忙完{random.choice(keywords)}，{random.choice(feelings)}",
            f"{random.choice(actions)}的时候就在想，这活儿挺{random.choice(feelings)}的"
        ]
        
        return random.choice(templates)
    
    def _get_emotion_expression(self, emotional_state):
        """获取情绪相关表达"""
        emotion_expressions = {
            'happy': [
                "挺开心的",
                "心情不错",
                "感觉挺好",
                "乐呵",
                "美滋滋"
            ],
            'sad': [
                "有点难过",
                "心情不太好",
                "有点丧",
                "情绪低落",
                "不太开心"
            ],
            'calm': [
                "挺平静的",
                "心情还行",
                "没什么波澜",
                "挺淡定的",
                "心平气和"
            ],
            'excited': [
                "挺激动的",
                "有点兴奋",
                "感觉很有劲",
                "期待得很",
                "心里痒痒的"
            ],
            'anxious': [
                "有点焦虑",
                "心里不踏实",
                "压力有点大",
                "有点慌",
                "坐立不安"
            ],
            'angry': [
                "有点生气",
                "心里不爽",
                "有点烦躁",
                "火气有点大",
                "想发火"
            ],
            'neutral': [
                "还行吧",
                "一般般",
                "没什么感觉",
                "就这样",
                "凑合"
            ],
            'inspiring': [
                "挺有干劲的",
                "感觉有奔头",
                "心里有劲儿",
                "充满期待",
                "想努力一把"
            ],
            'thoughtful': [
                "想了很多",
                "有点感悟",
                "心里有感触",
                "琢磨了会儿",
                "想通了点事"
            ],
            'grateful': [
                "挺感谢的",
                "心里暖暖的",
                "很珍惜",
                "感恩",
                "觉得挺幸运"
            ],
            'encouraging': [
                "想给自己打气",
                "觉得要坚持",
                "想努力",
                "正能量满满",
                "想分享点正能量"
            ]
        }
        
        expressions = emotion_expressions.get(emotional_state, emotion_expressions['neutral'])
        return random.choice(expressions) if expressions else ''
    
    def _get_personality_expression(self, personality):
        """获取性格相关表达"""
        personality_expressions = {
            'friendly': [
                "喜欢跟人聊天",
                "朋友挺重要的",
                "爱分享",
                "喜欢热闹",
                "喜欢帮人"
            ],
            'humorous': [
                "生活嘛，得有点乐子",
                "爱开玩笑",
                "快乐最重要",
                "喜欢轻松点的氛围",
                "幽默能解决不少问题"
            ],
            'quiet': [
                "喜欢安静",
                "一个人待着挺好",
                "享受独处",
                "喜欢想事情",
                "安静点舒服"
            ],
            'active': [
                "喜欢运动",
                "闲不住",
                "爱折腾",
                "生活得有活力",
                "喜欢挑战"
            ],
            'thoughtful': [
                "爱琢磨事",
                "喜欢想深点",
                "喜欢分析",
                "理解很重要",
                "喜欢深聊"
            ],
            'outgoing': [
                "喜欢社交",
                "爱交朋友",
                "喜欢聊天",
                "喜欢热闹",
                "爱分享生活"
            ],
            'calm': [
                "比较淡定",
                "喜欢稳定",
                "从容点好",
                "享受平静",
                "不爱折腾"
            ],
            'energetic': [
                "精力充沛",
                "喜欢忙起来",
                "活力满满",
                "喜欢充实",
                "享受奋斗"
            ],
            'creative': [
                "喜欢创新",
                "创意很重要",
                "爱尝试新东西",
                "独特挺好的",
                "喜欢创造"
            ],
            'practical': [
                "讲究实用",
                "务实点好",
                "喜欢解决问题",
                "效率很重要",
                "脚踏实地"
            ],
            'optimistic': [
                "比较乐观",
                "相信会好的",
                "看好未来",
                "积极点",
                "往好处想"
            ],
            'sincere': [
                "比较真诚",
                "诚实很重要",
                "喜欢真实",
                "真心换真心",
                "坦诚点好"
            ],
            'gentle': [
                "性格温和",
                "善良点好",
                "温柔点",
                "体贴很重要",
                "关心人"
            ],
            'confident': [
                "比较自信",
                "相信自己",
                "有勇气",
                "坚定点",
                "敢挑战"
            ],
            'humble': [
                "比较谦虚",
                "爱学习",
                "喜欢进步",
                "成长很重要",
                "愿意改进"
            ]
        }
        
        expressions = personality_expressions.get(personality, personality_expressions['friendly'])
        return random.choice(expressions) if expressions else ''
    
    def _get_interest_topics(self, interests):
        """获取兴趣相关话题"""
        if not interests:
            return []
        
        interest_topics = []
        
        # 解析兴趣
        if isinstance(interests, dict):
            main_interests = interests.get('main_interests', [])
            specific_interests = interests.get('specific_interests', [])
        elif isinstance(interests, str):
            try:
                interests_dict = json.loads(interests)
                main_interests = interests_dict.get('main_interests', [])
                specific_interests = interests_dict.get('specific_interests', [])
            except (json.JSONDecodeError, TypeError):
                main_interests = []
                specific_interests = []
        else:
            main_interests = []
            specific_interests = []
        
        # 生成兴趣相关话题
        all_interests = main_interests + specific_interests
        for interest in all_interests:
            if interest:
                interest_topics.append(f"对{interest}挺感兴趣的")
                interest_topics.append(f"喜欢{interest}")
                interest_topics.append(f"最近在玩{interest}")
                interest_topics.append(f"{interest}挺有意思的")
        
        return interest_topics
    
    def _optimize_by_speaking_style(self, content, speaking_style):
        """根据说话风格优化内容"""
        if speaking_style == 'casual':
            # 随意风格：简化表达
            content = content.replace('作为', '我是')
            content = content.replace('让我感到', '我觉得')
            content = content.replace('总能给我带来', '让我')
            content = content.replace('这个职业', '这份工作')
        elif speaking_style == 'formal':
            # 正式风格：增加正式表达
            content = content.replace('我觉得', '我认为')
            content = content.replace('让我', '使我')
            content = content.replace('很', '非常')
        
        return content
    
    def _optimize_by_personality(self, content, robot_profile):
        """根据性格优化内容"""
        personality = robot_profile['personality']
        
        if personality == 'thoughtful':
            if len(content) < 30:
                content += "，这让我思考了很多"
        elif personality == 'creative':
            if random.random() < 0.3:
                content += "，这是一种新的体验"
        elif personality == 'practical':
            content = content[:50]
        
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
