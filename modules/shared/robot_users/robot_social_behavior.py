"""
机器人社交行为模拟系统
模拟真实人类的社交行为模式
"""

import random
from datetime import datetime, timedelta
from config.database import BaseMySql


class RobotSocialBehaviorService:
    """机器人社交行为模拟服务类"""
    
    def __init__(self):
        self.db = BaseMySql()
        
        # 社交行为模式
        self.social_patterns = {
            'morning_person': {
                'active_hours': (7, 12),
                'preferred_activities': ['post', 'like', 'comment'],
                'energy_level': 'high',
                'social_frequency': 0.8
            },
            'afternoon_person': {
                'active_hours': (12, 18),
                'preferred_activities': ['comment', 'follow', 'like'],
                'energy_level': 'medium',
                'social_frequency': 0.6
            },
            'evening_person': {
                'active_hours': (18, 23),
                'preferred_activities': ['post', 'comment'],
                'energy_level': 'medium',
                'social_frequency': 0.7
            },
            'night_person': {
                'active_hours': (23, 7),
                'preferred_activities': ['like', 'read'],
                'energy_level': 'low',
                'social_frequency': 0.3
            }
        }
        
        # 社交距离层次
        self.social_distance_levels = {
            'intimate': {
                'interaction_probability': 0.9,
                'response_time': (1, 5),
                'expression_style': 'casual',
                'can_joke': True,
                'can_use_emoji': True
            },
            'close': {
                'interaction_probability': 0.7,
                'response_time': (5, 15),
                'expression_style': 'friendly',
                'can_joke': True,
                'can_use_emoji': True
            },
            'casual': {
                'interaction_probability': 0.5,
                'response_time': (15, 30),
                'expression_style': 'polite',
                'can_joke': False,
                'can_use_emoji': True
            },
            'distant': {
                'interaction_probability': 0.3,
                'response_time': (30, 60),
                'expression_style': 'formal',
                'can_joke': False,
                'can_use_emoji': False
            }
        }
        
        # 社交触发因素
        self.social_triggers = {
            'content_quality': {
                'high_quality': {'interaction_boost': 0.3},
                'medium_quality': {'interaction_boost': 0.1},
                'low_quality': {'interaction_boost': -0.1}
            },
            'timing': {
                'optimal': {'interaction_boost': 0.2},
                'normal': {'interaction_boost': 0.0},
                'poor': {'interaction_boost': -0.2}
            },
            'mood_match': {
                'matched': {'interaction_boost': 0.15},
                'neutral': {'interaction_boost': 0.0},
                'mismatched': {'interaction_boost': -0.15}
            }
        }
    
    def get_current_social_pattern(self, robot_id):
        """获取当前社交行为模式"""
        current_hour = datetime.now().hour
        
        # 确定时间段
        if 7 <= current_hour < 12:
            pattern = self.social_patterns['morning_person']
        elif 12 <= current_hour < 18:
            pattern = self.social_patterns['afternoon_person']
        elif 18 <= current_hour < 23:
            pattern = self.social_patterns['evening_person']
        else:
            pattern = self.social_patterns['night_person']
        
        # 获取机器人配置
        robot_config = self.db.select_one(
            'robot_users_config',
            where='robot_id = %s',
            where_params=(robot_id,)
        )
        
        if not robot_config:
            return pattern
        
        # 根据性格调整模式
        personality = robot_config.get('personality', 'friendly')
        
        if personality == 'introvert':
            pattern['social_frequency'] *= 0.7
            pattern['energy_level'] = self._lower_energy_level(pattern['energy_level'])
        elif personality == 'extrovert':
            pattern['social_frequency'] *= 1.3
            pattern['energy_level'] = self._raise_energy_level(pattern['energy_level'])
        
        return pattern
    
    def _lower_energy_level(self, current_level):
        """降低能量等级"""
        levels = ['low', 'medium', 'high']
        try:
            index = levels.index(current_level)
            return levels[max(0, index - 1)]
        except ValueError:
            return 'low'
    
    def _raise_energy_level(self, current_level):
        """提高能量等级"""
        levels = ['low', 'medium', 'high']
        try:
            index = levels.index(current_level)
            return levels[min(len(levels) - 1, index + 1)]
        except ValueError:
            return 'high'
    
    def calculate_interaction_probability(self, robot_id, target_user_id, content_type='post'):
        """计算互动概率"""
        # 获取当前社交模式
        social_pattern = self.get_current_social_pattern(robot_id)
        base_probability = social_pattern['social_frequency']
        
        # 获取与目标用户的关系
        relationship = self.db.select_one(
            'robot_relationships',
            where='robot_id = %s AND target_user_id = %s',
            where_params=(robot_id, target_user_id)
        )
        
        if relationship:
            # 根据关系确定社交距离
            affinity = relationship['affinity']
            if affinity >= 80:
                distance_level = self.social_distance_levels['intimate']
            elif affinity >= 60:
                distance_level = self.social_distance_levels['close']
            elif affinity >= 40:
                distance_level = self.social_distance_levels['casual']
            else:
                distance_level = self.social_distance_levels['distant']
            
            base_probability *= distance_level['interaction_probability']
        
        # 评估内容质量
        content_quality = self._assess_content_quality(content_type)
        base_probability += self.social_triggers['content_quality'][content_quality]['interaction_boost']
        
        # 评估时机
        timing = self._assess_timing()
        base_probability += self.social_triggers['timing'][timing]['interaction_boost']
        
        # 评估情绪匹配
        mood_match = self._assess_mood_match(robot_id, target_user_id)
        base_probability += self.social_triggers['mood_match'][mood_match]['interaction_boost']
        
        # 确保概率在合理范围内
        return max(0.0, min(1.0, base_probability))
    
    def _assess_content_quality(self, content_type):
        """评估内容质量"""
        # 简化的内容质量评估
        quality_factors = {
            'post_with_image': 'high_quality',
            'post_with_video': 'high_quality',
            'post_text_only': 'medium_quality',
            'comment_meaningful': 'high_quality',
            'comment_simple': 'medium_quality',
            'comment_generic': 'low_quality'
        }
        
        return quality_factors.get(content_type, 'medium_quality')
    
    def _assess_timing(self):
        """评估时机"""
        current_hour = datetime.now().hour
        current_day = datetime.now().weekday()
        
        # 周末更容易互动
        if current_day >= 5:  # 周六、周日
            if 10 <= current_hour <= 22:
                return 'optimal'
        
        # 工作日的高峰时段
        if current_day < 5:
            if 12 <= current_hour <= 14 or 18 <= current_hour <= 21:
                return 'optimal'
        
        # 其他时间
        if 9 <= current_hour <= 22:
            return 'normal'
        
        return 'poor'
    
    def _assess_mood_match(self, robot_id, target_user_id):
        """评估情绪匹配"""
        # 获取机器人的情绪
        robot_config = self.db.select_one(
            'robot_users_config',
            where='robot_id = %s',
            where_params=(robot_id,)
        )
        
        if not robot_config:
            return 'neutral'
        
        robot_emotion = robot_config.get('emotional_state', 'neutral')
        
        # 获取目标用户的最近情绪（简化处理）
        target_config = self.db.select_one(
            'robot_users_config',
            where='robot_id = %s',
            where_params=(target_user_id,)
        )
        
        if not target_config:
            return 'neutral'
        
        target_emotion = target_config.get('emotional_state', 'neutral')
        
        # 判断情绪匹配
        positive_emotions = ['happy', 'excited', 'confident']
        negative_emotions = ['sad', 'anxious', 'angry', 'tired']
        neutral_emotions = ['calm', 'neutral', 'surprised']
        
        if (robot_emotion in positive_emotions and target_emotion in positive_emotions) or \
           (robot_emotion in negative_emotions and target_emotion in negative_emotions) or \
           (robot_emotion in neutral_emotions and target_emotion in neutral_emotions):
            return 'matched'
        elif robot_emotion in positive_emotions and target_emotion in negative_emotions:
            return 'mismatched'
        else:
            return 'neutral'
    
    def simulate_social_response_delay(self, robot_id, target_user_id):
        """模拟社交响应延迟"""
        # 获取与目标用户的关系
        relationship = self.db.select_one(
            'robot_relationships',
            where='robot_id = %s AND target_user_id = %s',
            where_params=(robot_id, target_user_id)
        )
        
        if relationship:
            affinity = relationship['affinity']
            
            # 根据关系确定响应延迟
            if affinity >= 80:
                # 亲密关系：1-5分钟
                delay_range = (1, 5)
            elif affinity >= 60:
                # 亲密关系：5-15分钟
                delay_range = (5, 15)
            elif affinity >= 40:
                # 普通关系：15-30分钟
                delay_range = (15, 30)
            else:
                # 疏远关系：30-60分钟
                delay_range = (30, 60)
        else:
            # 陌生人：30-60分钟
            delay_range = (30, 60)
        
        # 添加随机性
        base_delay = random.randint(delay_range[0], delay_range[1])
        
        # 根据当前社交模式调整
        social_pattern = self.get_current_social_pattern(robot_id)
        energy_level = social_pattern['energy_level']
        
        if energy_level == 'high':
            delay_range = (max(1, delay_range[0] - 5), delay_range[1])
        elif energy_level == 'low':
            delay_range = (delay_range[0], delay_range[1] + 30)
        
        return random.randint(delay_range[0], delay_range[1])
    
    def determine_social_action(self, robot_id, available_actions):
        """确定社交行动"""
        # 获取当前社交模式
        social_pattern = self.get_current_social_pattern(robot_id)
        
        # 根据能量等级和偏好活动筛选行动
        preferred_activities = social_pattern['preferred_activities']
        energy_level = social_pattern['energy_level']
        
        # 根据能量等级调整可用行动
        if energy_level == 'low':
            # 低能量：减少主动行动
            available_actions = [a for a in available_actions if a in ['like', 'read']]
        elif energy_level == 'high':
            # 高能量：增加主动行动
            available_actions = available_actions
        else:
            # 中等能量：正常行动
            available_actions = [a for a in available_actions if a in preferred_activities]
        
        # 随机选择行动
        if available_actions:
            return random.choice(available_actions)
        
        return None
    
    def should_initiate_interaction(self, robot_id, target_user_id):
        """判断是否应该主动发起互动"""
        # 计算互动概率
        interaction_prob = self.calculate_interaction_probability(
            robot_id, 
            target_user_id, 
            'post'
        )
        
        # 随机决定是否互动
        return random.random() < interaction_prob
    
    def get_social_expressions(self, robot_id, context_type='general'):
        """获取社交表达建议"""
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
        
        # 根据性格和情绪生成表达
        expressions = {
            'greeting': self._generate_greeting(personality, emotional_state),
            'farewell': self._generate_farewell(personality, emotional_state),
            'agreement': self._generate_agreement(personality, emotional_state),
            'disagreement': self._generate_disagreement(personality, emotional_state),
            'compliment': self._generate_compliment(personality, emotional_state),
            'encouragement': self._generate_encouragement(personality, emotional_state)
        }
        
        return expressions.get(context_type, {})
    
    def _generate_greeting(self, personality, emotional_state):
        """生成问候语"""
        greetings = {
            'friendly': {
                'happy': ['哈哈，你好啊！', '嗨，很高兴见到你！', '你好呀！'],
                'neutral': ['你好！', '嗨！', '嘿！'],
                'sad': ['你好...', '嗨...', '嘿...']
            },
            'humorous': {
                'happy': ['哈哈，又见面了！', '哟，来啦！', '嘿嘿，你好！'],
                'neutral': ['哈喽！', '哟！', '嘿！'],
                'sad': ['唉，你好...', '哈喽...', '哟...']
            },
            'quiet': {
                'happy': ['你好。', '嗨。', '嘿。'],
                'neutral': ['你好。', '嗨。', '嗯。'],
                'sad': ['你好...', '...', '嗯...']
            }
        }
        
        personality_greetings = greetings.get(personality, greetings['friendly'])
        emotion_greetings = personality_greetings.get(emotional_state, personality_greetings['neutral'])
        
        return random.choice(emotion_greetings)
    
    def _generate_farewell(self, personality, emotional_state):
        """生成告别语"""
        farewells = {
            'friendly': {
                'happy': ['拜拜！', '下次见！', '回见！'],
                'neutral': ['再见！', '拜拜！', '回见！'],
                'sad': ['再见...', '拜拜...', '回见...']
            },
            'humorous': {
                'happy': ['溜了溜了！', '撤了撤了！', '拜拜了！'],
                'neutral': ['撤了！', '溜了！', '拜拜！'],
                'sad': ['唉，撤了...', '溜了...', '拜拜...']
            },
            'quiet': {
                'happy': ['再见。', '拜拜。', '回见。'],
                'neutral': ['再见。', '拜拜。', '嗯，再见。'],
                'sad': ['再见...', '...', '拜拜...']
            }
        }
        
        personality_farewells = farewells.get(personality, farewells['friendly'])
        emotion_farewells = personality_farewells.get(emotional_state, personality_farewells['neutral'])
        
        return random.choice(emotion_farewells)
    
    def _generate_agreement(self, personality, emotional_state):
        """生成同意表达"""
        agreements = {
            'friendly': {
                'happy': ['哈哈，对啊！', '没错没错！', '是啊是啊！'],
                'neutral': ['嗯嗯，对。', '是的。', '没错。'],
                'sad': ['嗯...', '是啊...', '对...']
            },
            'humorous': {
                'happy': ['哈哈，必须的！', '没错没错！', '就是就是！'],
                'neutral': ['嗯嗯，对。', '是滴。', '没错。'],
                'sad': ['唉，对啊...', '嗯...', '是啊...']
            },
            'quiet': {
                'happy': ['对。', '是的。', '没错。'],
                'neutral': ['嗯。', '对。', '是的。'],
                'sad': ['嗯...', '...', '对...']
            }
        }
        
        personality_agreements = agreements.get(personality, agreements['friendly'])
        emotion_agreements = personality_agreements.get(emotional_state, personality_agreements['neutral'])
        
        return random.choice(emotion_agreements)
    
    def _generate_disagreement(self, personality, emotional_state):
        """生成不同意表达"""
        disagreements = {
            'friendly': {
                'happy': ['哈哈，不太一样呢', '我觉得不是这样', '可能吧'],
                'neutral': ['嗯，不太一样。', '我觉得不是。', '可能不是。'],
                'sad': ['嗯...', '我觉得...', '可能...']
            },
            'humorous': {
                'happy': ['哈哈，这就不一样了', '不对不对', '这就不对了'],
                'neutral': ['嗯嗯，不太一样。', '不对哦。', '这就不对了。'],
                'sad': ['唉...', '不太一样...', '不对...']
            },
            'quiet': {
                'happy': ['不太一样。', '不是这样。', '可能不是。'],
                'neutral': ['嗯，不太一样。', '不是。', '可能不是。'],
                'sad': ['嗯...', '...', '可能...']
            }
        }
        
        personality_disagreements = disagreements.get(personality, disagreements['friendly'])
        emotion_disagreements = personality_disagreements.get(emotional_state, personality_disagreements['neutral'])
        
        return random.choice(emotion_disagreements)
    
    def _generate_compliment(self, personality, emotional_state):
        """生成赞美表达"""
        compliments = {
            'friendly': {
                'happy': ['哈哈，太棒了！', '真好啊！', '厉害了！'],
                'neutral': ['嗯，不错。', '挺好的。', '厉害。'],
                'sad': ['嗯...', '挺好的...', '厉害...']
            },
            'humorous': {
                'happy': ['哈哈，牛逼啊！', '太厉害了！', '绝了！'],
                'neutral': ['嗯嗯，不错哦。', '挺好的。', '厉害哦。'],
                'sad': ['唉...', '不错...', '厉害...']
            },
            'quiet': {
                'happy': ['不错。', '很好。', '厉害。'],
                'neutral': ['嗯，不错。', '挺好的。', '厉害。'],
                'sad': ['嗯...', '不错...', '厉害...']
            }
        }
        
        personality_compliments = compliments.get(personality, compliments['friendly'])
        emotion_compliments = personality_compliments.get(emotional_state, personality_compliments['neutral'])
        
        return random.choice(emotion_compliments)
    
    def _generate_encouragement(self, personality, emotional_state):
        """生成鼓励表达"""
        encouragements = {
            'friendly': {
                'happy': ['加油！', '可以的！', '继续！'],
                'neutral': ['嗯，加油。', '可以的。', '继续。'],
                'sad': ['嗯...', '加油...', '可以...']
            },
            'humorous': {
                'happy': ['冲冲冲！', '奥利给！', '加油加油！'],
                'neutral': ['嗯嗯，加油哦。', '可以的。', '继续哦。'],
                'sad': ['唉...', '加油...', '可以...']
            },
            'quiet': {
                'happy': ['加油。', '可以。', '继续。'],
                'neutral': ['嗯，加油。', '可以。', '继续。'],
                'sad': ['嗯...', '加油...', '可以...']
            }
        }
        
        personality_encouragements = encouragements.get(personality, encouragements['friendly'])
        emotion_encouragements = personality_encouragements.get(emotional_state, personality_encouragements['neutral'])
        
        return random.choice(emotion_encouragements)
    
    def simulate_social_fatigue(self, robot_id):
        """模拟社交疲劳"""
        # 获取今日互动次数
        today = datetime.now().date()
        daily_stats = self.db.select_one(
            'robot_daily_stats',
            where='robot_id = %s AND stat_date = %s',
            where_params=(robot_id, today)
        )
        
        if not daily_stats:
            return 0.0
        
        total_interactions = (
            daily_stats.get('posts_count', 0) +
            daily_stats.get('likes_count', 0) +
            daily_stats.get('comments_count', 0) +
            daily_stats.get('follows_count', 0)
        )
        
        # 计算社交疲劳度
        max_daily_interactions = 50
        fatigue_level = min(1.0, total_interactions / max_daily_interactions)
        
        return fatigue_level
    
    def should_take_social_break(self, robot_id):
        """判断是否应该休息"""
        fatigue_level = self.simulate_social_fatigue(robot_id)
        
        # 疲劳度超过0.8时建议休息
        return fatigue_level > 0.8
    
    def get_social_energy(self, robot_id):
        """获取社交能量"""
        # 获取当前社交模式
        social_pattern = self.get_current_social_pattern(robot_id)
        
        # 计算社交疲劳
        fatigue_level = self.simulate_social_fatigue(robot_id)
        
        # 根据疲劳度调整能量
        base_energy = {
            'high': 1.0,
            'medium': 0.7,
            'low': 0.4
        }
        
        adjusted_energy = base_energy[social_pattern['energy_level']] * (1.0 - fatigue_level)
        
        return {
            'energy_level': social_pattern['energy_level'],
            'energy_value': adjusted_energy,
            'fatigue_level': fatigue_level,
            'should_rest': fatigue_level > 0.8
        }
