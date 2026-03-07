"""
机器人上下文理解系统
让机器人能够理解对话情境、社交场景、隐含意义
"""

import json
import re
from datetime import datetime, timedelta
from config.database import BaseMySql


class RobotContextUnderstandingService:
    """机器人上下文理解服务类"""
    
    def __init__(self):
        self.db = BaseMySql()
        
        # 对话情境类型
        self.conversation_contexts = {
            'greeting': {
                'keywords': ['你好', '嗨', '哈喽', '早上好', '晚上好', '在吗'],
                'response_style': 'friendly',
                'typical_length': 'short'
            },
            'farewell': {
                'keywords': ['再见', '拜拜', '回见', '晚安', '走了'],
                'response_style': 'warm',
                'typical_length': 'short'
            },
            'compliment': {
                'keywords': ['厉害', '棒', '不错', '好看', '漂亮', '帅气', '优秀'],
                'response_style': 'grateful',
                'typical_length': 'medium'
            },
            'complaint': {
                'keywords': ['烦', '累', '难过', '生气', '郁闷', '不开心'],
                'response_style': 'empathetic',
                'typical_length': 'medium'
            },
            'question': {
                'keywords': ['?', '？', '吗', '怎么', '什么', '为什么', '如何'],
                'response_style': 'informative',
                'typical_length': 'medium'
            },
            'sharing': {
                'keywords': ['分享', '告诉', '说', '讲', '聊'],
                'response_style': 'engaged',
                'typical_length': 'medium'
            },
            'joking': {
                'keywords': ['哈哈', '嘿嘿', '呵呵', '笑', '开玩笑'],
                'response_style': 'humorous',
                'typical_length': 'short'
            },
            'serious': {
                'keywords': ['认真', '严肃', '重要', '正式'],
                'response_style': 'serious',
                'typical_length': 'long'
            }
        }
        
        # 社交场景类型
        self.social_scenes = {
            'casual_chat': {
                'description': '轻松聊天',
                'tone': 'relaxed',
                'formality': 'low',
                'topics': ['生活', '兴趣', '娱乐']
            },
            'work_related': {
                'description': '工作相关',
                'tone': 'professional',
                'formality': 'medium',
                'topics': ['工作', '项目', '任务']
            },
            'emotional_support': {
                'description': '情感支持',
                'tone': 'supportive',
                'formality': 'low',
                'topics': ['情感', '心情', '感受']
            },
            'information_sharing': {
                'description': '信息分享',
                'tone': 'informative',
                'formality': 'medium',
                'topics': ['知识', '新闻', '资讯']
            },
            'problem_solving': {
                'description': '解决问题',
                'tone': 'focused',
                'formality': 'medium',
                'topics': ['问题', '解决方案', '建议']
            },
            'celebration': {
                'description': '庆祝',
                'tone': 'excited',
                'formality': 'low',
                'topics': ['成功', '成就', '喜事']
            }
        }
        
        # 隐含意义模式
        self.implicit_meanings = {
            'polite_refusal': {
                'patterns': ['可能不行', '不太方便', '再看看', '下次吧'],
                'actual_meaning': '不想做/不能做',
                'response_strategy': 'accept'
            },
            'subtle_hints': {
                'patterns': ['最近有点忙', '事情比较多', '时间紧张'],
                'actual_meaning': '不想花时间',
                'response_strategy': 'understand'
            },
            'modesty': {
                'patterns': ['还行吧', '一般般', '没什么'],
                'actual_meaning': '谦虚/低调',
                'response_strategy': 'praise'
            },
            'concern': {
                'patterns': ['你还好吗', '最近怎么样', '注意身体'],
                'actual_meaning': '关心/在意',
                'response_strategy': 'thank'
            },
            'sarcasm': {
                'patterns': ['呵呵', '真棒', '厉害了'],
                'actual_meaning': '讽刺/反话',
                'response_strategy': 'ignore_or_playful'
            }
        }
        
        # 情感转换规则
        self.emotion_transitions = {
            'happy': {
                'positive_stimulus': 'excited',
                'negative_stimulus': 'calm',
                'neutral_stimulus': 'happy'
            },
            'sad': {
                'positive_stimulus': 'calm',
                'negative_stimulus': 'anxious',
                'neutral_stimulus': 'sad'
            },
            'angry': {
                'positive_stimulus': 'calm',
                'negative_stimulus': 'angry',
                'neutral_stimulus': 'tired'
            },
            'anxious': {
                'positive_stimulus': 'calm',
                'negative_stimulus': 'anxious',
                'neutral_stimulus': 'tired'
            },
            'calm': {
                'positive_stimulus': 'happy',
                'negative_stimulus': 'tired',
                'neutral_stimulus': 'calm'
            },
            'tired': {
                'positive_stimulus': 'calm',
                'negative_stimulus': 'anxious',
                'neutral_stimulus': 'tired'
            }
        }
    
    def analyze_conversation_context(self, robot_id, message, conversation_history=None):
        """分析对话情境"""
        context_analysis = {
            'conversation_type': self._identify_conversation_type(message),
            'social_scene': self._identify_social_scene(message, conversation_history),
            'implicit_meaning': self._detect_implicit_meaning(message),
            'emotional_tone': self._detect_emotional_tone(message),
            'intent': self._detect_intent(message),
            'urgency': self._assess_urgency(message),
            'formality_level': self._assess_formality_level(message)
        }
        
        return context_analysis
    
    def _identify_conversation_type(self, message):
        """识别对话类型"""
        for context_type, context_data in self.conversation_contexts.items():
            for keyword in context_data['keywords']:
                if keyword in message:
                    return {
                        'type': context_type,
                        'response_style': context_data['response_style'],
                        'typical_length': context_data['typical_length']
                    }
        
        return {
            'type': 'general',
            'response_style': 'friendly',
            'typical_length': 'medium'
        }
    
    def _identify_social_scene(self, message, conversation_history=None):
        """识别社交场景"""
        # 简化的场景识别
        if any(kw in message for kw in ['工作', '项目', '任务', '会议']):
            return self.social_scenes['work_related']
        elif any(kw in message for kw in ['难过', '不开心', '心情', '感受']):
            return self.social_scenes['emotional_support']
        elif any(kw in message for kw in ['问题', '解决', '建议', '怎么办']):
            return self.social_scenes['problem_solving']
        elif any(kw in message for kw in ['成功', '恭喜', '庆祝', '开心']):
            return self.social_scenes['celebration']
        elif any(kw in message for kw in ['分享', '告诉', '说']):
            return self.social_scenes['information_sharing']
        else:
            return self.social_scenes['casual_chat']
    
    def _detect_implicit_meaning(self, message):
        """检测隐含意义"""
        for meaning_type, meaning_data in self.implicit_meanings.items():
            for pattern in meaning_data['patterns']:
                if pattern in message:
                    return {
                        'type': meaning_type,
                        'actual_meaning': meaning_data['actual_meaning'],
                        'response_strategy': meaning_data['response_strategy']
                    }
        
        return None
    
    def _detect_emotional_tone(self, message):
        """检测情感基调"""
        positive_emotions = ['开心', '高兴', '快乐', '兴奋', '喜欢', '爱', '棒', '好', '优秀', '厉害']
        negative_emotions = ['难过', '伤心', '生气', '愤怒', '烦恼', '郁闷', '累', '痛苦', '讨厌', '恨']
        neutral_emotions = ['还行', '一般', '普通', '可以', '不错', '还好']
        
        positive_count = sum(1 for emotion in positive_emotions if emotion in message)
        negative_count = sum(1 for emotion in negative_emotions if emotion in message)
        neutral_count = sum(1 for emotion in neutral_emotions if emotion in message)
        
        if positive_count > negative_count and positive_count > neutral_count:
            return 'positive'
        elif negative_count > positive_count and negative_count > neutral_count:
            return 'negative'
        elif neutral_count > positive_count and neutral_count > negative_count:
            return 'neutral'
        else:
            return 'neutral'
    
    def _detect_intent(self, message):
        """检测意图"""
        if '?' in message or '？' in message:
            return 'question'
        elif any(kw in message for kw in ['请', '帮', '能不能', '可不可以']):
            return 'request'
        elif any(kw in message for kw in ['分享', '告诉', '说', '讲']):
            return 'share'
        elif any(kw in message for kw in ['谢谢', '感谢', '多谢']):
            return 'thank'
        elif any(kw in message for kw in ['对不起', '抱歉', '不好意思']):
            return 'apology'
        else:
            return 'general'
    
    def _assess_urgency(self, message):
        """评估紧急程度"""
        urgent_keywords = ['急', '紧急', '马上', '立刻', '赶紧', '快点']
        
        urgent_count = sum(1 for kw in urgent_keywords if kw in message)
        
        if urgent_count >= 2:
            return 'high'
        elif urgent_count == 1:
            return 'medium'
        else:
            return 'low'
    
    def _assess_formality_level(self, message):
        """评估正式程度"""
        formal_keywords = ['您', '请', '谢谢', '抱歉', '不好意思']
        informal_keywords = ['你', '哈哈', '嘿嘿', '呵呵', '嘛', '呢', '啊']
        
        formal_count = sum(1 for kw in formal_keywords if kw in message)
        informal_count = sum(1 for kw in informal_keywords if kw in message)
        
        if formal_count > informal_count:
            return 'formal'
        elif informal_count > formal_count:
            return 'informal'
        else:
            return 'neutral'
    
    def understand_social_situation(self, robot_id, situation_data):
        """理解社交情境"""
        # 获取机器人配置
        robot_config = self.db.select_one(
            'robot_users_config',
            where='robot_id = %s',
            where_params=(robot_id,)
        )
        
        if not robot_config:
            return {}
        
        personality = robot_config.get('personality', 'friendly')
        emotional_state = robot_config.get('emotional_state', 'neutral')
        
        # 分析情境
        situation_analysis = {
            'social_scene': self._analyze_social_scene(situation_data),
            'appropriate_behavior': self._determine_appropriate_behavior(
                personality, 
                emotional_state, 
                situation_data
            ),
            'conversation_flow': self._predict_conversation_flow(
                personality, 
                emotional_state, 
                situation_data
            ),
            'potential_risks': self._identify_potential_risks(
                personality, 
                emotional_state, 
                situation_data
            )
        }
        
        return situation_analysis
    
    def _analyze_social_scene(self, situation_data):
        """分析社交场景"""
        scene_type = situation_data.get('scene_type', 'casual')
        participants = situation_data.get('participants', [])
        topic = situation_data.get('topic', '')
        
        scene_analysis = {
            'type': scene_type,
            'description': self.social_scenes.get(scene_type, {}).get('description', '普通场景'),
            'tone': self.social_scenes.get(scene_type, {}).get('tone', 'neutral'),
            'formality': self.social_scenes.get(scene_type, {}).get('formality', 'medium'),
            'expected_topics': self.social_scenes.get(scene_type, {}).get('topics', []),
            'participant_count': len(participants),
            'topic_relevance': self._assess_topic_relevance(topic, scene_type)
        }
        
        return scene_analysis
    
    def _assess_topic_relevance(self, topic, scene_type):
        """评估话题相关性"""
        if not topic:
            return 'neutral'
        
        scene_data = self.social_scenes.get(scene_type, {})
        expected_topics = scene_data.get('topics', [])
        
        for expected_topic in expected_topics:
            if expected_topic in topic:
                return 'high'
        
        return 'medium'
    
    def _determine_appropriate_behavior(self, personality, emotional_state, situation_data):
        """确定适当行为"""
        scene_type = situation_data.get('scene_type', 'casual')
        scene_data = self.social_scenes.get(scene_type, {})
        
        # 根据性格和情绪确定行为
        behavior = {
            'speaking_style': self._determine_speaking_style(personality, scene_data),
            'emotional_expression': self._determine_emotional_expression(emotional_state, scene_data),
            'interaction_level': self._determine_interaction_level(personality, scene_data),
            'response_speed': self._determine_response_speed(personality, scene_data)
        }
        
        return behavior
    
    def _determine_speaking_style(self, personality, scene_data):
        """确定说话风格"""
        formality = scene_data.get('formality', 'medium')
        
        if personality == 'friendly':
            if formality == 'low':
                return 'casual'
            elif formality == 'medium':
                return 'friendly'
            else:
                return 'polite'
        elif personality == 'humorous':
            if formality == 'low':
                return 'humorous'
            elif formality == 'medium':
                return 'friendly'
            else:
                return 'polite'
        elif personality == 'quiet':
            if formality == 'low':
                return 'brief'
            elif formality == 'medium':
                return 'polite'
            else:
                return 'formal'
        else:
            return 'friendly'
    
    def _determine_emotional_expression(self, emotional_state, scene_data):
        """确定情感表达"""
        tone = scene_data.get('tone', 'neutral')
        
        if emotional_state == 'happy':
            if tone == 'relaxed':
                return 'cheerful'
            elif tone == 'supportive':
                return 'warm'
            else:
                return 'positive'
        elif emotional_state == 'sad':
            if tone == 'supportive':
                return 'empathetic'
            else:
                return 'calm'
        elif emotional_state == 'angry':
            if tone == 'focused':
                return 'serious'
            else:
                return 'calm'
        elif emotional_state == 'anxious':
            if tone == 'supportive':
                return 'vulnerable'
            else:
                return 'calm'
        else:
            return 'neutral'
    
    def _determine_interaction_level(self, personality, scene_data):
        """确定互动水平"""
        tone = scene_data.get('tone', 'neutral')
        
        if personality == 'extrovert':
            if tone == 'relaxed':
                return 'high'
            elif tone == 'supportive':
                return 'high'
            else:
                return 'medium'
        elif personality == 'introvert':
            if tone == 'relaxed':
                return 'medium'
            elif tone == 'supportive':
                return 'medium'
            else:
                return 'low'
        else:
            return 'medium'
    
    def _determine_response_speed(self, personality, scene_data):
        """确定响应速度"""
        tone = scene_data.get('tone', 'neutral')
        
        if personality == 'friendly':
            if tone == 'relaxed':
                return 'normal'
            elif tone == 'supportive':
                return 'quick'
            else:
                return 'normal'
        elif personality == 'humorous':
            if tone == 'relaxed':
                return 'quick'
            elif tone == 'supportive':
                return 'normal'
            else:
                return 'normal'
        elif personality == 'quiet':
            if tone == 'relaxed':
                return 'slow'
            elif tone == 'supportive':
                return 'normal'
            else:
                return 'slow'
        else:
            return 'normal'
    
    def _predict_conversation_flow(self, personality, emotional_state, situation_data):
        """预测对话流程"""
        scene_type = situation_data.get('scene_type', 'casual')
        
        flow = {
            'opening': self._predict_opening(personality, scene_type),
            'main_content': self._predict_main_content(personality, emotional_state, scene_type),
            'closing': self._predict_closing(personality, scene_type),
            'expected_duration': self._predict_duration(personality, scene_type)
        }
        
        return flow
    
    def _predict_opening(self, personality, scene_type):
        """预测开场"""
        if scene_type == 'casual_chat':
            if personality == 'friendly':
                return 'greeting + small_talk'
            elif personality == 'humorous':
                return 'joke + greeting'
            else:
                return 'greeting'
        elif scene_type == 'work_related':
            return 'formal_greeting + topic_introduction'
        elif scene_type == 'emotional_support':
            return 'empathetic_opening + concern'
        else:
            return 'greeting'
    
    def _predict_main_content(self, personality, emotional_state, scene_type):
        """预测主要内容"""
        if scene_type == 'casual_chat':
            return 'casual_conversation + sharing'
        elif scene_type == 'work_related':
            return 'topic_discussion + problem_solving'
        elif scene_type == 'emotional_support':
            return 'emotional_support + listening'
        elif scene_type == 'problem_solving':
            return 'analysis + suggestions'
        else:
            return 'general_conversation'
    
    def _predict_closing(self, personality, scene_type):
        """预测结束"""
        if scene_type == 'casual_chat':
            if personality == 'friendly':
                return 'farewell + future_plan'
            elif personality == 'humorous':
                return 'joke + farewell'
            else:
                return 'farewell'
        elif scene_type == 'work_related':
            return 'summary + next_steps + farewell'
        elif scene_type == 'emotional_support':
            return 'encouragement + farewell'
        else:
            return 'farewell'
    
    def _predict_duration(self, personality, scene_type):
        """预测持续时间"""
        if personality == 'extrovert':
            if scene_type == 'casual_chat':
                return 'long'
            elif scene_type == 'work_related':
                return 'medium'
            else:
                return 'medium'
        elif personality == 'introvert':
            if scene_type == 'casual_chat':
                return 'short'
            elif scene_type == 'work_related':
                return 'medium'
            else:
                return 'short'
        else:
            return 'medium'
    
    def _identify_potential_risks(self, personality, emotional_state, situation_data):
        """识别潜在风险"""
        risks = []
        
        # 情绪风险
        if emotional_state in ['angry', 'anxious']:
            risks.append({
                'type': 'emotional',
                'risk': '情绪失控',
                'probability': 'medium',
                'mitigation': '保持冷静，深呼吸'
            })
        
        # 性格风险
        if personality == 'extrovert':
            risks.append({
                'type': 'personality',
                'risk': '过度表达',
                'probability': 'low',
                'mitigation': '注意倾听他人'
            })
        elif personality == 'introvert':
            risks.append({
                'type': 'personality',
                'risk': '表达不足',
                'probability': 'medium',
                'mitigation': '主动表达想法'
            })
        
        # 场景风险
        scene_type = situation_data.get('scene_type', 'casual')
        if scene_type == 'work_related' and personality == 'humorous':
            risks.append({
                'type': 'scene',
                'risk': '幽默不当',
                'probability': 'medium',
                'mitigation': '注意场合和对象'
            })
        
        return risks
    
    def generate_context_aware_response(self, robot_id, message, context_analysis):
        """生成上下文感知的响应"""
        # 获取机器人配置
        robot_config = self.db.select_one(
            'robot_users_config',
            where='robot_id = %s',
            where_params=(robot_id,)
        )
        
        if not robot_config:
            return "好的，我明白了。"
        
        personality = robot_config.get('personality', 'friendly')
        emotional_state = robot_config.get('emotional_state', 'neutral')
        
        # 根据上下文分析生成响应
        conversation_type = context_analysis.get('conversation_type', {})
        response_style = conversation_type.get('response_style', 'friendly')
        typical_length = conversation_type.get('typical_length', 'medium')
        
        # 生成响应
        response = self._generate_response_by_style(
            response_style, 
            personality, 
            emotional_state, 
            typical_length
        )
        
        return response
    
    def _generate_response_by_style(self, response_style, personality, emotional_state, length):
        """根据风格生成响应"""
        responses = {
            'friendly': {
                'short': ['哈哈，好的！', '嗯嗯，没问题！', '好的呀！'],
                'medium': ['哈哈，这个有意思！', '嗯嗯，我明白了。', '好的，我记住了。'],
                'long': ['哈哈，这个太有意思了！我觉得...']
            },
            'warm': {
                'short': ['好的！', '嗯嗯！', '没问题！'],
                'medium': ['好的，我理解了。', '嗯嗯，谢谢你的关心。', '没问题，我会的。'],
                'long': ['好的，我真的很感动，谢谢你...']
            },
            'grateful': {
                'short': ['谢谢！', '谢谢啦！', '多谢！'],
                'medium': ['谢谢你的夸奖！', '谢谢，我很开心。', '多谢，我会继续努力的。'],
                'long': ['谢谢你的夸奖，我真的很开心，我会继续努力的！']
            },
            'empathetic': {
                'short': ['嗯...', '我理解...', '没事的...'],
                'medium': ['我理解你的感受。', '没事的，都会过去的。', '我理解，别太难过。'],
                'long': ['我理解你的感受，这种感觉确实很难受，但都会过去的...']
            },
            'informative': {
                'short': ['好的。', '明白了。', '知道了。'],
                'medium': ['好的，我明白了。', '明白了，谢谢你告诉我。', '知道了，我记住了。'],
                'long': ['好的，我明白了。这个问题确实需要仔细考虑...']
            },
            'engaged': {
                'short': ['嗯嗯！', '好的！', '有意思！'],
                'medium': ['嗯嗯，继续说！', '好的，我听着呢。', '有意思，我想听听。'],
                'long': ['嗯嗯，这个有意思！我想了解更多...']
            },
            'humorous': {
                'short': ['哈哈！', '嘿嘿！', '呵呵！'],
                'medium': ['哈哈，有意思！', '嘿嘿，这个好笑。', '呵呵，逗死我了。'],
                'long': ['哈哈，这个太有意思了！笑死我了...']
            },
            'serious': {
                'short': ['好的。', '明白。', '收到。'],
                'medium': ['好的，我明白了。', '明白，我会认真对待。', '收到，我会处理的。'],
                'long': ['好的，我明白了。这个问题很重要，我会认真对待...']
            }
        }
        
        style_responses = responses.get(response_style, responses['friendly'])
        length_responses = style_responses.get(length, style_responses['medium'])
        
        return random.choice(length_responses)
    
    def track_conversation_context(self, robot_id, conversation_id, context_data):
        """跟踪对话上下文"""
        context_record = {
            'robot_id': robot_id,
            'conversation_id': conversation_id,
            'context_data': json.dumps(context_data, ensure_ascii=False),
            'created_at': datetime.now()
        }
        
        # 这里可以存储到数据库
        # memory_id = self.db.insert('conversation_context', context_record)
        
        return True
    
    def get_conversation_context(self, robot_id, conversation_id):
        """获取对话上下文"""
        # 从数据库获取上下文
        context_records = self.db.query(
            '''SELECT * FROM conversation_context 
            WHERE robot_id = %s AND conversation_id = %s
            ORDER BY created_at DESC 
            LIMIT 10''',
            (robot_id, conversation_id)
        )
        
        contexts = []
        for record in context_records:
            try:
                context_data = json.loads(record.get('context_data', '{}'))
                contexts.append({
                    'id': record['id'],
                    'context': context_data,
                    'created_at': record['created_at']
                })
            except json.JSONDecodeError:
                continue
        
        return contexts
