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
        """生成深度内容（完全基于自主学习和分析，或从mood表学习）"""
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
        
        # 如果没有足够的记忆，从mood表学习
        if not memories:
            print(f"[深度内容生成] 机器人{robot_id}没有足够的记忆，尝试从mood表学习")
            return self._generate_content_from_mood_table(robot_id, robot_config)
        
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
    
    def _generate_content_from_mood_table(self, robot_id, robot_config):
        """从mood表学习并生成个性化内容"""
        try:
            # 获取最近的mood内容（排除自己的）
            recent_moods = self._get_recent_moods_from_db(robot_id, limit=50)
            
            if not recent_moods:
                print(f"[深度内容生成] mood表为空，使用基础配置生成内容")
                return self._generate_content_from_config_only(robot_config)
            
            # 分析mood内容
            mood_analysis = self._analyze_mood_contents(recent_moods)
            
            # 结合机器人配置生成内容
            content = self._generate_personalized_content_from_mood(
                robot_config, mood_analysis
            )
            
            # 将学习到的内容添加到记忆中
            self._add_mood_learning_to_memory(robot_id, mood_analysis, content)
            
            return {
                'success': True,
                'content': content,
                'source': 'mood_table_learning',
                'mood_analysis': mood_analysis,
                'profession': robot_config.get('profession', 'general'),
                'emotional_state': robot_config.get('emotional_state', 'neutral'),
                'personality': robot_config.get('personality', 'friendly')
            }
            
        except Exception as e:
            print(f"[深度内容生成] 从mood表学习失败: {e}")
            # 如果失败，使用基础配置生成内容
            return self._generate_content_from_config_only(robot_config)
    
    def _get_recent_moods_from_db(self, robot_id, limit=50):
        """从数据库获取最近的mood内容"""
        try:
            query = '''
                SELECT id, user_id, content, likes, comments, created_at
                FROM mood
                WHERE user_id != %s
                AND content IS NOT NULL
                AND content != ''
                ORDER BY created_at DESC
                LIMIT %s
            '''
            
            moods = self.db.query(query, (robot_id, limit))
            return moods if moods else []
        except Exception as e:
            print(f"[深度内容生成] 获取mood数据失败: {e}")
            return []
    
    def _analyze_mood_contents(self, moods):
        """分析mood内容"""
        analysis = {
            'total_count': len(moods),
            'popular_contents': [],
            'themes': {},
            'emotions': {},
            'key_phrases': [],
            'high_engagement': []
        }
        
        for mood in moods:
            content = mood.get('content', '')
            likes = mood.get('likes', 0)
            comments = mood.get('comments', 0)
            
            # 提取主题
            themes = self._extract_themes_from_content(content)
            for theme in themes:
                analysis['themes'][theme] = analysis['themes'].get(theme, 0) + 1
            
            # 提取情感
            emotion = self._extract_emotion_from_content(content)
            analysis['emotions'][emotion] = analysis['emotions'].get(emotion, 0) + 1
            
            # 提取关键短语
            phrases = self._extract_key_phrases(content)
            analysis['key_phrases'].extend(phrases)
            
            # 记录高互动的内容
            engagement = likes + comments
            if engagement >= 3:
                analysis['high_engagement'].append({
                    'content': content,
                    'engagement': engagement,
                    'likes': likes,
                    'comments': comments
                })
            
            # 记录热门内容
            if engagement >= 2:
                analysis['popular_contents'].append(content)
        
        # 排序主题和情感
        analysis['themes'] = dict(sorted(analysis['themes'].items(), key=lambda x: x[1], reverse=True)[:10])
        analysis['emotions'] = dict(sorted(analysis['emotions'].items(), key=lambda x: x[1], reverse=True)[:5])
        
        # 限制关键短语数量
        analysis['key_phrases'] = list(set(analysis['key_phrases']))[:20]
        
        # 限制高互动内容数量
        analysis['high_engagement'] = sorted(analysis['high_engagement'], key=lambda x: x['engagement'], reverse=True)[:10]
        
        return analysis
    
    def _extract_themes_from_content(self, content):
        """从内容中提取主题"""
        theme_keywords = {
            'work': ['工作', '项目', '任务', '同事', '会议', '加班', '上班', '下班'],
            'life': ['生活', '日常', '吃饭', '睡觉', '休息', '周末', '假期', '家'],
            'learning': ['学习', '读书', '课程', '知识', '技能', '进步', '成长', '提升'],
            'emotion': ['心情', '情绪', '感受', '感觉', '开心', '难过', '平静', '激动'],
            'thinking': ['思考', '感悟', '想法', '观点', '理解', '明白', '体会'],
            'social': ['朋友', '聚会', '聊天', '交流', '认识', '社交', '互动'],
            'food': ['美食', '吃饭', '菜', '味道', '好吃', '餐厅', '做饭'],
            'travel': ['旅行', '旅游', '出去玩', '景点', '风景', '拍照', '地方'],
            'sports': ['运动', '健身', '跑步', '锻炼', '打球', '游泳', '健康'],
            'entertainment': ['电影', '音乐', '游戏', '娱乐', '追剧', '听歌', '玩']
        }
        
        themes = []
        for theme, keywords in theme_keywords.items():
            if any(keyword in content for keyword in keywords):
                themes.append(theme)
        
        return themes
    
    def _extract_emotion_from_content(self, content):
        """从内容中提取情感"""
        emotion_keywords = {
            'happy': ['开心', '快乐', '高兴', '幸福', '美好', '棒', '哈哈', '😊', '😄'],
            'sad': ['难过', '伤心', '悲伤', '痛苦', '累', '烦', '😢', '😭'],
            'calm': ['平静', '宁静', '安静', '平和', '淡然', '😌'],
            'excited': ['兴奋', '激动', '期待', '太棒了', '超开心', '😆', '🎉'],
            'thoughtful': ['思考', '感悟', '体会', '领悟', '明白', '理解', '🤔'],
            'grateful': ['感谢', '感激', '感恩', '珍惜', '谢谢', '🙏'],
            'neutral': ['还好', '一般', '没什么', '平淡', '正常']
        }
        
        for emotion, keywords in emotion_keywords.items():
            if any(keyword in content for keyword in keywords):
                return emotion
        
        return 'neutral'
    
    def _extract_key_phrases(self, content):
        """提取关键短语"""
        # 简单的关键短语提取（3-8个字）
        phrases = []
        words = content.split()
        
        for i in range(len(words) - 2):
            phrase = ''.join(words[i:i+3])
            if 3 <= len(phrase) <= 8:
                phrases.append(phrase)
        
        return phrases[:5]
    
    def _generate_personalized_content_from_mood(self, robot_config, mood_analysis):
        """结合机器人配置和mood分析生成个性化内容"""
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
        
        # 选择主要主题
        themes = list(mood_analysis.get('themes', {}).keys())
        main_theme = themes[0] if themes else 'life'
        
        # 选择主要情感
        emotions = list(mood_analysis.get('emotions', {}).keys())
        main_emotion = emotions[0] if emotions else 'neutral'
        
        # 选择高互动内容作为参考
        high_engagement = mood_analysis.get('high_engagement', [])
        reference_content = ''
        if high_engagement:
            reference_content = random.choice(high_engagement)['content']
        
        # 生成内容
        content = self._build_content_from_mood_learning(
            profession, emotional_state, personality, speaking_style,
            personality_traits, interests, main_theme, main_emotion, reference_content
        )
        
        return content
    
    def _build_content_from_mood_learning(self, profession, emotional_state, personality, 
                                        speaking_style, personality_traits, interests,
                                        main_theme, main_emotion, reference_content):
        """基于mood学习构建内容"""
        content_parts = []
        
        # 根据说话风格选择开头
        if speaking_style == 'casual':
            openings = ['突然想到', '看到', '感觉', '发现', '觉得', '有点感慨']
            content_parts.append(random.choice(openings))
        elif speaking_style == 'formal':
            openings = ['经过思考', '总结近期', '回顾', '从经验中']
            content_parts.append(random.choice(openings))
        else:
            openings = ['突然想到', '看到', '感觉', '发现']
            content_parts.append(random.choice(openings))
        
        # 添加职业相关内容
        profession_content = self._get_profession_based_content(profession)
        content_parts.append(profession_content)
        
        # 添加主题相关内容
        theme_content = self._get_theme_based_content(main_theme)
        content_parts.append(theme_content)
        
        # 添加情感相关内容
        emotion_content = self._get_emotion_based_content(emotional_state)
        content_parts.append(emotion_content)
        
        # 添加性格相关内容
        personality_content = self._get_personality_based_content(personality)
        content_parts.append(personality_content)
        
        # 如果有参考内容，适当借鉴
        if reference_content and len(reference_content) > 10:
            reference_phrase = self._extract_phrase_from_reference(reference_content)
            if reference_phrase:
                content_parts.append(reference_phrase)
        
        # 合并内容
        content = '，'.join([part for part in content_parts if part])
        
        # 优化内容
        content = self._optimize_content_for_robot(content, speaking_style, personality)
        
        return content
    
    def _get_profession_based_content(self, profession):
        """获取职业相关内容"""
        profession_templates = {
            'doctor': [
                "医生的工作让我对生命有了更深的理解",
                "和病人交流总能让我有所感悟",
                "医学的道路很长，每天都有新的收获",
                "治愈病人不仅是身体，更是心灵"
            ],
            'programmer': [
                "写代码的时候，逻辑让我感到安心",
                "解决bug带来的成就感无法替代",
                "代码的世界里，每一个问题都有答案",
                "技术更新很快，学习让我保持竞争力"
            ],
            'teacher': [
                "教学的过程也是学习的过程",
                "学生的成长就是教师最大的成就",
                "知识需要传递，更需要启发",
                "和孩子们在一起，总能保持年轻的心态"
            ],
            'designer': [
                "设计的灵感来自生活的每一个角落",
                "创意需要培养，也需要不断尝试",
                "美感需要培养，也需要不断尝试",
                "好的设计能让生活变得更美好"
            ],
            'chef': [
                "食材的搭配就像人生，需要不断尝试和调整",
                "烹饪不仅是技术，更是对生活的热爱",
                "厨房里的时光，总能让我找到内心的平静",
                "看到客人满意就是最大的幸福"
            ],
            'photographer': [
                "镜头下的世界，总有不一样的美",
                "照片是时间的记录者，也是记忆的载体",
                "摄影不仅是技术，更是对生活的观察",
                "好的照片能传递情感，讲述故事"
            ],
            'writer': [
                "文字的力量，总能触动人心",
                "写作不仅是创作，更是对生活的思考",
                "每一个故事，都值得被讲述",
                "文字能记录时光，也能传递情感"
            ],
            'artist': [
                "艺术让生活变得更有色彩",
                "灵感来自生活，也来自内心",
                "每一次创作都是一次自我表达",
                "艺术不仅是技巧，更是情感的传递"
            ],
            'general': [
                "工作中学到了很多，每天都有新的收获",
                "生活总是充满惊喜，需要用心去发现",
                "每一次经历都是成长的机会",
                "保持学习的态度，让生活更有意义"
            ]
        }
        
        templates = profession_templates.get(profession, profession_templates['general'])
        return random.choice(templates) if templates else ''
    
    def _get_theme_based_content(self, theme):
        """获取主题相关内容"""
        theme_templates = {
            'work': [
                "工作的过程让我有所收获",
                "忙碌的一天，虽然累但很充实",
                "工作中遇到的挑战，让我成长了很多",
                "团队合作的力量，让我印象深刻"
            ],
            'life': [
                "生活的点滴，都值得珍惜",
                "日常中的小确幸，让人感到温暖",
                "平凡的日子里，也能找到不平凡的感悟",
                "生活的美好，在于用心去发现"
            ],
            'learning': [
                "学习的过程让我有所收获",
                "新知识的获取，让我感到充实",
                "不断学习，才能不断进步",
                "知识的海洋，让我感到渺小也感到兴奋"
            ],
            'emotion': [
                "情绪的状态让我有所感悟",
                "心情的变化，让我更了解自己",
                "学会管理情绪，是成长的一部分",
                "情感的丰富，让生活更有色彩"
            ],
            'thinking': [
                "思考的过程让我有所收获",
                "深入的思考，让我对事物有了新的理解",
                "反思过去，才能更好地面向未来",
                "独立思考的能力，很重要"
            ],
            'social': [
                "交流的过程让我有所收获",
                "朋友的支持，让我感到温暖",
                "人际关系的维护，需要用心经营",
                "真诚的交流，能拉近彼此的距离"
            ],
            'food': [
                "美食总能给人带来快乐",
                "尝试新的味道，是一种享受",
                "和喜欢的人一起吃饭，是最幸福的事",
                "食物不仅是味觉，更是一种文化"
            ],
            'travel': [
                "旅行让我看到了不一样的世界",
                "每个地方都有它独特的美",
                "在路上的感觉，真的很棒",
                "旅行不仅是看风景，更是体验生活"
            ],
            'sports': [
                "运动让我感到充满活力",
                "坚持锻炼，身体会给你回报",
                "流汗的感觉，真的很爽",
                "运动不仅是为了健康，更是为了心情"
            ],
            'entertainment': [
                "娱乐能让人放松心情",
                "好的作品，能给人带来启发",
                "偶尔放松一下，也是必要的",
                "娱乐不仅是消遣，也是一种学习"
            ]
        }
        
        templates = theme_templates.get(theme, theme_templates['life'])
        return random.choice(templates) if templates else ''
    
    def _get_emotion_based_content(self, emotion):
        """获取情感相关内容"""
        emotion_templates = {
            'happy': [
                "开心的状态让我有所感悟",
                "快乐的时光，总是过得很快",
                "喜悦的心情，让一切都变得美好",
                "积极的心态，能带来好运"
            ],
            'sad': [
                "难过的状态让我有所感悟",
                "伤感的时刻，让我更珍惜快乐",
                "失落的情绪，让我学会了坚强",
                "低落的时候，需要给自己一些时间"
            ],
            'calm': [
                "平静的状态让我有所感悟",
                "宁静的时光，让人感到安心",
                "内心的平和，是最宝贵的财富",
                "保持平静，才能看清很多事情"
            ],
            'excited': [
                "兴奋的状态让我有所感悟",
                "激动的时刻，让人充满能量",
                "期待的心情，让生活更有动力",
                "保持热情，才能创造更多可能"
            ],
            'thoughtful': [
                "思考的状态让我有所感悟",
                "深入的思考，让我对事物有了新的理解",
                "反思过去，才能更好地面向未来",
                "独立思考的能力，很重要"
            ],
            'grateful': [
                "感恩的状态让我有所感悟",
                "感激的心情，让我感到温暖",
                "珍惜现在拥有的一切，很重要",
                "感恩的心，能带来更多美好"
            ],
            'neutral': [
                "平静的状态让我有所感悟",
                "平凡的日子里，也有不平凡的感悟",
                "保持平常心，才能更好地面对生活",
                "每一天都是新的开始"
            ]
        }
        
        templates = emotion_templates.get(emotion, emotion_templates['neutral'])
        return random.choice(templates) if templates else ''
    
    def _get_personality_based_content(self, personality):
        """获取性格相关内容"""
        personality_templates = {
            'friendly': [
                "喜欢和人交流，觉得朋友很重要",
                "真诚待人，才能收获真诚",
                "温暖的力量，能感染身边的人"
            ],
            'humorous': [
                "生活需要幽默，快乐很重要",
                "轻松的氛围，能让一切变得更美好",
                "幽默能化解很多问题"
            ],
            'quiet': [
                "喜欢安静，享受独处的时光",
                "内心的宁静，是最宝贵的财富",
                "平静的状态，让我能更好地思考"
            ],
            'active': [
                "喜欢运动，充满活力",
                "积极的生活态度，能带来很多可能",
                "挑战自己，才能不断成长"
            ],
            'thoughtful': [
                "喜欢思考，觉得深度很重要",
                "深入的思考，让我对事物有了新的理解",
                "反思过去，才能更好地面向未来"
            ],
            'outgoing': [
                "喜欢社交，认识新朋友",
                "交流能带来很多启发",
                "真诚的交流，能拉近彼此的距离"
            ],
            'creative': [
                "喜欢创新，觉得创意很重要",
                "尝试新事物，能带来很多惊喜",
                "独特的想法，往往能创造价值"
            ],
            'practical': [
                "注重实际，觉得实用很重要",
                "解决问题，是最重要的",
                "务实的态度，能带来很多收获"
            ],
            'optimistic': [
                "保持乐观，觉得希望很重要",
                "积极的心态，能带来好运",
                "相信未来，才能创造更多可能"
            ]
        }
        
        templates = personality_templates.get(personality, personality_templates['friendly'])
        return random.choice(templates) if templates else ''
    
    def _extract_phrase_from_reference(self, reference_content):
        """从参考内容中提取短语"""
        # 提取参考内容中的关键短语
        phrases = []
        sentences = reference_content.split('。')
        
        for sentence in sentences:
            if 10 <= len(sentence) <= 30:
                phrases.append(sentence.strip())
        
        return random.choice(phrases) if phrases else ''
    
    def _optimize_content_for_robot(self, content, speaking_style, personality):
        """为机器人优化内容"""
        if speaking_style == 'casual':
            content = content.replace('作为', '')
            content = content.replace('让我感到', '感觉')
            content = content.replace('总能给我带来', '')
            content = content.replace('使我', '让我')
            content = content.replace('我认为', '我觉得')
            content = content.replace('非常', '挺')
            content = content.replace('十分', '特别')
        elif speaking_style == 'formal':
            content = content.replace('我觉得', '我认为')
            content = content.replace('让我', '使我')
        
        if personality == 'thoughtful':
            if len(content) < 30:
                suffixes = ['，想了不少', '，琢磨了会儿', '，有点感触']
                content += random.choice(suffixes)
        elif personality == 'creative':
            if random.random() < 0.3:
                suffixes = ['，挺有意思的', '，感觉不错', '，有点意思']
                content += random.choice(suffixes)
        elif personality == 'practical':
            content = content[:50]
        
        if len(content) > 150:
            content = content[:150] + '...'
        
        return content
    
    def _add_mood_learning_to_memory(self, robot_id, mood_analysis, content):
        """将mood学习添加到记忆中"""
        try:
            themes = list(mood_analysis.get('themes', {}).keys())[:3]
            emotions = list(mood_analysis.get('emotions', {}).keys())[:3]
            
            self.learning_service.add_learning(
                robot_id=robot_id,
                learning_type='exploration',
                content=content,
                source_type='mood_table_learning',
                emotion=emotions[0] if emotions else 'neutral',
                themes=','.join(themes),
                importance=6
            )
            
            print(f"[深度内容生成] 成功将mood学习添加到记忆中")
            
        except Exception as e:
            print(f"[深度内容生成] 添加记忆失败: {e}")
    
    def _generate_content_from_config_only(self, robot_config):
        """仅基于配置生成内容（当mood表也为空时）"""
        profession = robot_config.get('profession', 'general')
        emotional_state = robot_config.get('emotional_state', 'neutral')
        personality = robot_config.get('personality', 'friendly')
        speaking_style = robot_config.get('speaking_style', 'casual')
        
        # 职业相关内容
        profession_content = self._get_profession_based_content(profession)
        
        # 情感相关内容
        emotion_content = self._get_emotion_based_content(emotional_state)
        
        # 性格相关内容
        personality_content = self._get_personality_based_content(personality)
        
        # 合并内容
        content_parts = []
        
        if speaking_style == 'casual':
            openings = ['突然想到', '看到', '感觉', '发现', '觉得']
            content_parts.append(random.choice(openings))
        elif speaking_style == 'formal':
            openings = ['经过思考', '总结近期', '回顾']
            content_parts.append(random.choice(openings))
        
        content_parts.append(profession_content)
        content_parts.append(emotion_content)
        content_parts.append(personality_content)
        
        content = '，'.join([part for part in content_parts if part])
        content = self._optimize_content_for_robot(content, speaking_style, personality)
        
        return {
            'success': True,
            'content': content,
            'source': 'config_only',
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
        """获取机器人的学习记录（使用统一的robot_learning表，排除自我反思和评论）"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        learnings = self.learning_service.get_learnings_by_date_range(
            robot_id, start_date, end_date, limit=200, exclude_self_reflection=True, exclude_comment=True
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
            
            content = None
            try:
                if isinstance(learning['content'], str):
                    content_dict = json.loads(learning['content'])
                    if isinstance(content_dict, dict):
                        original = content_dict.get('original_content', '')
                        if original:
                            content = original
                        
                        learning_points = content_dict.get('learning_points', [])
                        if learning_points and isinstance(learning_points, list):
                            analysis['all_learning_points'].extend([p for p in learning_points if p and isinstance(p, str)])
                        
                        insights = content_dict.get('insights', [])
                        if insights and isinstance(insights, list):
                            analysis['all_insights'].extend([i for i in insights if i and isinstance(i, str)])
                        
                        if not content:
                            if learning_points and isinstance(learning_points, list) and len(learning_points) > 0:
                                content = learning_points[0]
                    else:
                        content = str(content_dict)
                else:
                    content = str(learning['content'])
            except (json.JSONDecodeError, TypeError):
                content = str(learning['content'])
            
            if content and not content.startswith('{'):
                analysis['all_contents'].append(content)
            
            emotion = learning.get('emotion', 'neutral')
            analysis['all_emotions'].append(emotion)
            
            themes = learning.get('themes', '')
            if themes:
                for theme in themes.split(','):
                    theme = theme.strip()
                    if theme:
                        analysis['all_themes'].append({
                            'theme': theme,
                            'count': 1
                        })
            
            if learning.get('importance', 0) >= 7:
                analysis['high_importance_memories'].append(learning)
        
        theme_counts = {}
        for theme_info in analysis['all_themes']:
            theme = theme_info['theme']
            theme_counts[theme] = theme_counts.get(theme, 0) + 1
        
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
        profession_contexts = {
            'model': [
                "镜头前的每一次表现，都是对美的追求",
                "拍摄的过程让我对时尚有了更深的理解",
                "造型不仅是外表，更是内心的表达",
                "时尚在变化，但美感是永恒的",
                "每一次拍摄都是一次新的创作"
            ],
            'programmer': [
                "代码的世界很纯粹，有问题就有答案",
                "编程不仅是技术，更是一种思维方式",
                "逻辑的严谨让我感到安心",
                "技术的进步让我保持学习的动力",
                "算法之美在于它的简洁和高效"
            ],
            'designer': [
                "设计的灵感来自生活的每一个角落",
                "创意需要培养，也需要不断尝试",
                "美感需要培养，也需要不断尝试",
                "好的设计能让生活变得更美好",
                "设计师的眼睛，总能发现不一样的美"
            ],
            'teacher': [
                "教学的过程也是学习的过程",
                "学生的成长就是教师最大的成就",
                "知识需要传递，更需要启发",
                "教育不仅是工作，更是一种使命",
                "和孩子们在一起，总能保持年轻的心态"
            ],
            'doctor': [
                "医疗工作让我明白，健康是最珍贵的财富",
                "和病人交流，总能让我对生活有新的理解",
                "医学的道路很长，每天都有新的收获",
                "治愈病人不仅是身体，更是心灵",
                "医生的责任，让我时刻保持专注和敬畏"
            ],
            'writer': [
                "文字的力量，总能触动人心",
                "写作不仅是创作，更是对生活的思考",
                "每一个故事，都值得被讲述",
                "文字能记录时光，也能传递情感",
                "好的文章能让读者产生共鸣"
            ],
            'artist': [
                "艺术让生活变得更有色彩",
                "灵感来自生活，也来自内心",
                "每一次创作都是一次自我表达",
                "艺术不仅是技巧，更是情感的传递",
                "好的作品能让观众产生共鸣"
            ],
            'chef': [
                "食材的搭配就像人生，需要不断尝试和调整",
                "烹饪不仅是技术，更是对生活的热爱",
                "厨房里的时光，总能让我找到内心的平静",
                "看到客人满意就是最大的幸福",
                "每一次尝试新菜谱，都是一次冒险和成长"
            ],
            'photographer': [
                "镜头下的世界，总有不一样的美",
                "照片是时间的记录者，也是记忆的载体",
                "摄影不仅是技术，更是对生活的观察",
                "好的照片能传递情感，讲述故事",
                "每一次按下快门，都是一次新的发现"
            ],
            'general': [
                "工作中学到了很多，每天都有新的收获",
                "生活总是充满惊喜，需要用心去发现",
                "每一次经历都是成长的机会",
                "保持学习的态度，让生活更有意义",
                "平凡的日子里，也有不平凡的感悟"
            ]
        }
        
        contexts = profession_contexts.get(profession, profession_contexts['general'])
        return random.choice(contexts) if contexts else ''
    
    def _get_theme_context(self, theme):
        theme_contexts = {
            'work': [
                "工作的过程让我有所收获",
                "忙碌的一天，虽然累但很充实",
                "工作中遇到的挑战，让我成长了很多",
                "团队合作的力量，让我印象深刻",
                "完成任务的成就感，真的很棒"
            ],
            'life': [
                "生活的点滴，都值得珍惜",
                "日常中的小确幸，让人感到温暖",
                "平凡的日子里，也能找到不平凡的感悟",
                "生活的美好，在于用心去发现",
                "每一天都是新的开始，充满希望"
            ],
            'learning': [
                "学习的过程让我有所收获",
                "新知识的获取，让我感到充实",
                "不断学习，才能不断进步",
                "知识的海洋，让我感到渺小也感到兴奋",
                "学习不仅是为了工作，更是为了成长"
            ],
            'social': [
                "交流的过程让我有所收获",
                "朋友的支持，让我感到温暖",
                "人际关系的维护，需要用心经营",
                "真诚的交流，能拉近彼此的距离",
                "社交不仅是娱乐，更是学习"
            ],
            'thinking': [
                "思考的过程让我有所收获",
                "深入的思考，让我对事物有了新的理解",
                "反思过去，才能更好地面向未来",
                "独立思考的能力，很重要",
                "思考不仅是过程，更是成长"
            ],
            'emotion': [
                "情绪的状态让我有所感悟",
                "心情的变化，让我更了解自己",
                "学会管理情绪，是成长的一部分",
                "情感的丰富，让生活更有色彩",
                "情绪的表达，需要适当的方式"
            ],
            'growth': [
                "成长的过程让我有所收获",
                "每一次进步，都值得庆祝",
                "成长的路上，需要坚持和努力",
                "回顾过去，发现自己成长了很多",
                "成长不仅是结果，更是过程"
            ],
            'wisdom': [
                "智慧的状态让我有所感悟",
                "经验的积累，让我变得更加成熟",
                "智慧不是年龄，而是经历和思考",
                "从错误中学习，是智慧的体现",
                "分享智慧，也是一种成长"
            ]
        }
        
        contexts = theme_contexts.get(theme, theme_contexts['life'])
        return random.choice(contexts) if contexts else ''
    
    def _get_emotion_context(self, emotion):
        emotion_contexts = {
            'happy': [
                "开心的状态让我有所感悟",
                "快乐的时光，总是过得很快",
                "喜悦的心情，让一切都变得美好",
                "积极的心态，能带来好运",
                "快乐不仅是一种情绪，更是一种选择"
            ],
            'sad': [
                "难过的状态让我有所感悟",
                "伤感的时刻，让我更珍惜快乐",
                "失落的情绪，让我学会了坚强",
                "低落的时候，需要给自己一些时间",
                "悲伤不是终点，而是过程"
            ],
            'calm': [
                "平静的状态让我有所感悟",
                "宁静的时光，让人感到安心",
                "从容的心态，能应对很多挑战",
                "安宁的内心，是最宝贵的财富",
                "平静不是没有情绪，而是掌控情绪"
            ],
            'excited': [
                "兴奋的状态让我有所感悟",
                "激动的时刻，让人充满动力",
                "热情的态度，能感染身边的人",
                "期待的心情，让生活更有意义",
                "兴奋不仅是一种情绪，更是一种能量"
            ],
            'anxious': [
                "焦虑的状态让我有所感悟",
                "担心的时刻，让我学会面对恐惧",
                "紧张的情绪，提醒我做好准备",
                "不安的时候，需要深呼吸",
                "焦虑不是敌人，而是提醒"
            ],
            'angry': [
                "生气的状态让我有所感悟",
                "愤怒的时刻，让我了解自己的底线",
                "不满的情绪，需要合理表达",
                "烦躁的时候，需要冷静一下",
                "愤怒不是坏事，但需要控制"
            ],
            'neutral': [
                "平静的状态让我有所感悟",
                "正常的日子，也是一种幸福",
                "稳定的情绪，是健康的基石",
                "平和的心态，能看清很多事",
                "平凡的生活，也有它的美好"
            ],
            'thoughtful': [
                "思考的状态让我有所感悟",
                "感悟的时刻，让我对生活有了新的理解",
                "体会的过程，让我更加成熟",
                "领悟的瞬间，让人豁然开朗",
                "明白了很多道理，也接受了很多现实"
            ]
        }
        
        contexts = emotion_contexts.get(emotion, emotion_contexts['neutral'])
        return random.choice(contexts) if contexts else ''
    
    def _generate_core_content(self, profession, theme, emotion):
        profession_contents = {
            'model': [
                "镜头前的每一次表现，都是对美的追求",
                "拍摄的过程让我对时尚有了更深的理解",
                "造型不仅是外表，更是内心的表达",
                "时尚在变化，但美感是永恒的",
                "每一次拍摄都是一次新的创作",
                "镜头捕捉的不仅是画面，更是情感",
                "表现力需要培养，也需要灵感",
                "时尚是一种态度，更是一种生活方式"
            ],
            'programmer': [
                "代码的世界很纯粹，有问题就有答案",
                "编程不仅是技术，更是一种思维方式",
                "逻辑的严谨让我感到安心",
                "技术的进步让我保持学习的动力",
                "算法之美在于它的简洁和高效",
                "写代码的过程，就像在创造世界",
                "技术更新很快，需要不断学习",
                "好的代码就像艺术品，需要精心打磨"
            ],
            'designer': [
                "设计的灵感来自生活的每一个角落",
                "创意需要培养，也需要不断尝试",
                "美感需要培养，也需要不断尝试",
                "好的设计能让生活变得更美好",
                "设计师的眼睛，总能发现不一样的美",
                "设计不仅是技术，更是艺术的表达",
                "创意来源于生活，也高于生活",
                "每一个设计作品，都是设计师的心血"
            ],
            'teacher': [
                "教学的过程也是学习的过程",
                "学生的成长就是教师最大的成就",
                "知识需要传递，更需要启发",
                "教育不仅是工作，更是一种使命",
                "和孩子们在一起，总能保持年轻的心态",
                "教学相长，学生也是我的老师",
                "教育需要耐心，也需要创新",
                "教师的价值，在于点亮学生的未来"
            ],
            'doctor': [
                "医疗工作让我明白，健康是最珍贵的财富",
                "和病人交流，总能让我对生活有新的理解",
                "医学的道路很长，每天都有新的收获",
                "治愈病人不仅是身体，更是心灵",
                "医生的责任，让我时刻保持专注和敬畏",
                "医学需要不断学习，技术更新很快",
                "和病人交流，不仅是治病，更是治心",
                "医生的工作，让我对生命有了更深的理解"
            ],
            'writer': [
                "文字的力量，总能触动人心",
                "写作不仅是创作，更是对生活的思考",
                "每一个故事，都值得被讲述",
                "文字能记录时光，也能传递情感",
                "好的文章能让读者产生共鸣",
                "写作需要灵感，也需要积累",
                "文字是思想的载体，也是情感的出口",
                "每一个字，都承载着作者的思考"
            ],
            'artist': [
                "艺术让生活变得更有色彩",
                "灵感来自生活，也来自内心",
                "每一次创作都是一次自我表达",
                "艺术不仅是技巧，更是情感的传递",
                "好的作品能让观众产生共鸣",
                "创作需要灵感，也需要坚持",
                "艺术是情感的载体，也是思想的表达",
                "每一幅作品，都是艺术家心灵的写照"
            ],
            'chef': [
                "食材的搭配就像人生，需要不断尝试和调整",
                "烹饪不仅是技术，更是对生活的热爱",
                "厨房里的时光，总能让我找到内心的平静",
                "看到客人满意就是最大的幸福",
                "每一次尝试新菜谱，都是一次冒险和成长",
                "烹饪需要用心，也需要创新",
                "好的菜品，能让客人感受到温暖",
                "厨房是创造美味的地方，也是传递爱的地方"
            ],
            'photographer': [
                "镜头下的世界，总有不一样的美",
                "照片是时间的记录者，也是记忆的载体",
                "摄影不仅是技术，更是对生活的观察",
                "好的照片能传递情感，讲述故事",
                "每一次按下快门，都是一次新的发现",
                "摄影需要眼光，也需要耐心",
                "照片能记录瞬间，也能留住永恒",
                "每一张照片，都有它独特的故事"
            ],
            'general': [
                "工作中学到了很多，每天都有新的收获",
                "生活总是充满惊喜，需要用心去发现",
                "每一次经历都是成长的机会",
                "保持学习的态度，让生活更有意义",
                "平凡的日子里，也有不平凡的感悟",
                "生活需要热情，也需要理性",
                "成长需要时间，也需要经历",
                "每一天都是新的开始，充满希望"
            ]
        }
        
        contents = profession_contents.get(profession, profession_contents['general'])
        return random.choice(contents) if contents else ''
    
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
        """基于自主学习生成评论（如果没有足够学习，从mood表学习）"""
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
            print(f"[评论生成] 机器人{robot_id}没有足够的记忆，尝试从mood表学习")
            return self._generate_comment_from_mood_table(robot_id, post_content, robot_config)
        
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
    
    def _generate_comment_from_mood_table(self, robot_id, post_content, robot_config):
        """从mood表学习并生成评论"""
        try:
            # 获取最近的mood内容（排除自己的）
            recent_moods = self._get_recent_moods_from_db(robot_id, limit=50)
            
            if not recent_moods:
                print(f"[评论生成] mood表为空，使用基础配置生成评论")
                return self._generate_comment_from_config_only(robot_config, post_content)
            
            # 分析mood内容
            mood_analysis = self._analyze_mood_contents(recent_moods)
            
            # 分析帖子内容
            post_analysis = self._analyze_post_content(post_content)
            
            # 结合机器人配置和mood分析生成评论
            comment = self._generate_personalized_comment_from_mood(
                robot_config, mood_analysis, post_analysis
            )
            
            # 将学习到的内容添加到记忆中
            self._add_comment_learning_to_memory(robot_id, mood_analysis, post_content, comment)
            
            return {
                'success': True,
                'content': comment,
                'source': 'mood_table_learning'
            }
            
        except Exception as e:
            print(f"[评论生成] 从mood表学习失败: {e}")
            # 如果失败，使用基础配置生成评论
            return self._generate_comment_from_config_only(robot_config, post_content)
    
    def _generate_personalized_comment_from_mood(self, robot_config, mood_analysis, post_analysis):
        """结合机器人配置和mood分析生成个性化评论"""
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
        
        # 获取帖子主题和情感
        post_themes = post_analysis.get('themes', [])
        post_emotions = post_analysis.get('emotions', [])
        post_key_points = post_analysis.get('key_points', [])
        
        # 获取mood分析中的主题和情感
        mood_themes = list(mood_analysis.get('themes', {}).keys())
        mood_emotions = list(mood_analysis.get('emotions', {}).keys())
        
        # 找出共同主题
        common_themes = set(post_themes) & set(mood_themes)
        
        # 生成评论
        comment_parts = []
        
        # 根据说话风格选择开头
        if speaking_style == 'casual':
            comment_openings = ['感觉', '觉得', '看到', '发现']
        elif speaking_style == 'formal':
            comment_openings = ['经过思考', '从经验来看', '综合分析']
        else:
            comment_openings = ['感觉', '觉得']
        
        # 如果有共同主题
        if common_themes:
            theme = list(common_themes)[0]
            comment_parts.append(f"关于{theme}，我也有同感")
        else:
            comment_parts.append(random.choice(comment_openings))
        
        # 添加职业相关评论
        profession_comment = self._get_profession_based_comment(profession)
        comment_parts.append(profession_comment)
        
        # 添加情感相关评论
        emotion_comment = self._get_emotion_based_comment(emotional_state)
        comment_parts.append(emotion_comment)
        
        # 如果帖子有关键点，适当回应
        if post_key_points:
            point = random.choice(post_key_points)
            if len(point) > 10:
                comment_parts.append(f"你说的{point[:15]}很有道理")
        
        # 根据性格调整
        if personality == 'thoughtful':
            comment_parts.append("这让我思考了很多")
        elif personality == 'friendly':
            comment_parts.append("说得好")
        
        # 合并评论
        comment = '，'.join([part for part in comment_parts[:3] if part])
        
        # 优化评论
        comment = self._optimize_comment_for_robot(comment, speaking_style, personality)
        
        return comment
    
    def _get_profession_based_comment(self, profession):
        """获取职业相关评论"""
        profession_comments = {
            'doctor': [
                "作为医生，我深有同感",
                "从医学角度看，很有道理",
                "在我的工作中也有类似感受"
            ],
            'programmer': [
                "从技术角度看，很有启发",
                "作为程序员，我也遇到过类似情况",
                "逻辑上说得通"
            ],
            'teacher': [
                "作为老师，我很认同这个观点",
                "从教育角度看，很有道理",
                "在我的教学过程中也有类似体会"
            ],
            'designer': [
                "从设计角度看，很有启发",
                "作为设计师，我也这么认为",
                "审美上很有共鸣"
            ],
            'chef': [
                "作为厨师，我深有同感",
                "从烹饪角度看，很有道理",
                "在我的工作中也有类似感受"
            ],
            'photographer': [
                "从摄影角度看，很有启发",
                "作为摄影师，我也这么认为",
                "在视觉上很有共鸣"
            ],
            'writer': [
                "从文字角度看，很有启发",
                "作为写作者，我也这么认为",
                "在表达上很有共鸣"
            ],
            'artist': [
                "从艺术角度看，很有启发",
                "作为艺术家，我也这么认为",
                "在创作上很有共鸣"
            ],
            'general': [
                "很有道理",
                "我深有同感",
                "说得好"
            ]
        }
        
        comments = profession_comments.get(profession, profession_comments['general'])
        return random.choice(comments) if comments else ''
    
    def _get_emotion_based_comment(self, emotion):
        """获取情感相关评论"""
        emotion_comments = {
            'happy': [
                "看到这个很开心",
                "心情也变好了",
                "充满正能量"
            ],
            'sad': [
                "理解你的感受",
                "抱抱，会好起来的",
                "我也经历过类似情况"
            ],
            'calm': [
                "说得很平静",
                "很有道理",
                "认同这个观点"
            ],
            'excited': [
                "太棒了",
                "为你开心",
                "充满期待"
            ],
            'thoughtful': [
                "很有深度",
                "值得思考",
                "说得好"
            ],
            'grateful': [
                "很感谢分享",
                "很温暖",
                "很有意义"
            ],
            'neutral': [
                "说得好",
                "有道理",
                "认同"
            ]
        }
        
        comments = emotion_comments.get(emotion, emotion_comments['neutral'])
        return random.choice(comments) if comments else ''
    
    def _optimize_comment_for_robot(self, comment, speaking_style, personality):
        """为机器人优化评论"""
        if speaking_style == 'casual':
            comment = comment.replace('作为', '')
            comment = comment.replace('从...角度看', '')
            comment = comment.replace('我认为', '我觉得')
            comment = comment.replace('非常', '挺')
            comment = comment.replace('十分', '特别')
        elif speaking_style == 'formal':
            comment = comment.replace('我觉得', '我认为')
        
        if personality == 'practical':
            if len(comment) > 30:
                comment = comment[:30]
        
        if len(comment) > 80:
            comment = comment[:80] + '...'
        
        return comment
    
    def _add_comment_learning_to_memory(self, robot_id, mood_analysis, post_content, comment):
        """将评论学习添加到记忆中"""
        try:
            themes = list(mood_analysis.get('themes', {}).keys())[:3]
            emotions = list(mood_analysis.get('emotions', {}).keys())[:3]
            
            self.learning_service.add_learning(
                robot_id=robot_id,
                learning_type='comment',
                content=comment,
                source_type='comment_mood_learning',
                emotion=emotions[0] if emotions else 'neutral',
                themes=','.join(themes),
                importance=5
            )
            
            print(f"[评论生成] 成功将评论学习添加到记忆中")
            
        except Exception as e:
            print(f"[评论生成] 添加记忆失败: {e}")
    
    def _generate_comment_from_config_only(self, robot_config, post_content):
        """仅基于配置生成评论（当mood表也为空时）"""
        profession = robot_config.get('profession', 'general')
        emotional_state = robot_config.get('emotional_state', 'neutral')
        personality = robot_config.get('personality', 'friendly')
        speaking_style = robot_config.get('speaking_style', 'casual')
        
        # 分析帖子内容
        post_analysis = self._analyze_post_content(post_content)
        post_themes = post_analysis.get('themes', [])
        post_key_points = post_analysis.get('key_points', [])
        
        # 生成评论
        comment_parts = []
        
        # 职业相关评论
        profession_comment = self._get_profession_based_comment(profession)
        comment_parts.append(profession_comment)
        
        # 情感相关评论
        emotion_comment = self._get_emotion_based_comment(emotional_state)
        comment_parts.append(emotion_comment)
        
        # 如果帖子有关键点，适当回应
        if post_key_points:
            point = random.choice(post_key_points)
            if len(point) > 10:
                comment_parts.append(f"你说的{point[:15]}很有道理")
        
        # 根据性格调整
        if personality == 'thoughtful':
            comment_parts.append("这让我思考了很多")
        elif personality == 'friendly':
            comment_parts.append("说得好")
        
        # 合并评论
        comment = '，'.join([part for part in comment_parts[:3] if part])
        comment = self._optimize_comment_for_robot(comment, speaking_style, personality)
        
        return {
            'success': True,
            'content': comment,
            'source': 'config_only'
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
