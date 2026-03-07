"""
机器人行为规则系统
定义机器人的行为模式、反应规则和决策逻辑
"""

import random
import json
from datetime import datetime, timedelta


class RobotBehaviorRules:
    """机器人行为规则类"""
    
    def __init__(self):
        self.rules = self._load_rules()
    
    def _load_rules(self):
        """加载行为规则"""
        return {
            'posting_rules': {
                'frequency': {
                    'newborn': {'min_hours': 4, 'max_hours': 12},
                    'growing': {'min_hours': 3, 'max_hours': 10},
                    'mature': {'min_hours': 2, 'max_hours': 8},
                    'wise': {'min_hours': 1, 'max_hours': 6}
                },
                'content_types': {
                    'newborn': ['mood', 'weather', 'simple_life'],
                    'growing': ['mood', 'weather', 'life', 'thought'],
                    'mature': ['mood', 'weather', 'life', 'thought', 'work', 'reflection'],
                    'wise': ['mood', 'weather', 'life', 'thought', 'work', 'reflection', 'philosophy']
                },
                'emotional_influence': {
                    'happy': {'positive': 0.8, 'neutral': 0.2},
                    'sad': {'positive': 0.3, 'neutral': 0.5, 'negative': 0.2},
                    'excited': {'positive': 0.9, 'neutral': 0.1},
                    'calm': {'positive': 0.5, 'neutral': 0.5},
                    'tired': {'positive': 0.2, 'neutral': 0.6, 'negative': 0.2},
                    'anxious': {'positive': 0.1, 'neutral': 0.4, 'negative': 0.5},
                    'angry': {'positive': 0.1, 'neutral': 0.3, 'negative': 0.6},
                    'surprised': {'positive': 0.6, 'neutral': 0.4},
                    'confident': {'positive': 0.8, 'neutral': 0.2},
                    'nostalgic': {'positive': 0.4, 'neutral': 0.6}
                }
            },
            'interaction_rules': {
                'comment_probability': {
                    'newborn': 0.3,
                    'growing': 0.5,
                    'mature': 0.7,
                    'wise': 0.8
                },
                'like_probability': {
                    'newborn': 0.4,
                    'growing': 0.6,
                    'mature': 0.7,
                    'wise': 0.8
                },
                'follow_probability': {
                    'newborn': 0.2,
                    'growing': 0.4,
                    'mature': 0.5,
                    'wise': 0.6
                },
                'friend_request_probability': {
                    'newborn': 0.1,
                    'growing': 0.2,
                    'mature': 0.3,
                    'wise': 0.4
                }
            },
            'response_rules': {
                'response_time': {
                    'newborn': {'min_minutes': 5, 'max_minutes': 60},
                    'growing': {'min_minutes': 3, 'max_minutes': 45},
                    'mature': {'min_minutes': 2, 'max_minutes': 30},
                    'wise': {'min_minutes': 1, 'max_minutes': 20}
                },
                'response_depth': {
                    'newborn': {'min_words': 10, 'max_words': 30},
                    'growing': {'min_words': 20, 'max_words': 50},
                    'mature': {'min_words': 30, 'max_words': 80},
                    'wise': {'min_words': 40, 'max_words': 100}
                }
            },
            'social_rules': {
                'max_daily_interactions': {
                    'newborn': 20,
                    'growing': 40,
                    'mature': 60,
                    'wise': 80
                },
                'diversity_requirement': {
                    'newborn': 0.3,
                    'growing': 0.5,
                    'mature': 0.7,
                    'wise': 0.8
                },
                'relationship_maintenance': {
                    'newborn': {'days': 7, 'interactions': 1},
                    'growing': {'days': 5, 'interactions': 2},
                    'mature': {'days': 3, 'interactions': 3},
                    'wise': {'days': 2, 'interactions': 4}
                }
            },
            'emotional_rules': {
                'emotion_transitions': {
                    'happy': {
                        'excited': 0.2,
                        'calm': 0.5,
                        'neutral': 0.2,
                        'sad': 0.05,
                        'nostalgic': 0.05
                    },
                    'sad': {
                        'calm': 0.3,
                        'neutral': 0.4,
                        'tired': 0.2,
                        'anxious': 0.1
                    },
                    'excited': {
                        'happy': 0.4,
                        'confident': 0.3,
                        'calm': 0.2,
                        'surprised': 0.1
                    },
                    'calm': {
                        'happy': 0.2,
                        'neutral': 0.5,
                        'nostalgic': 0.2,
                        'confident': 0.1
                    },
                    'tired': {
                        'calm': 0.4,
                        'neutral': 0.4,
                        'sad': 0.2
                    },
                    'anxious': {
                        'calm': 0.3,
                        'neutral': 0.3,
                        'sad': 0.2,
                        'tired': 0.2
                    },
                    'angry': {
                        'calm': 0.3,
                        'neutral': 0.4,
                        'sad': 0.2,
                        'anxious': 0.1
                    },
                    'surprised': {
                        'happy': 0.3,
                        'excited': 0.3,
                        'calm': 0.3,
                        'confident': 0.1
                    },
                    'confident': {
                        'happy': 0.3,
                        'excited': 0.2,
                        'calm': 0.4,
                        'neutral': 0.1
                    },
                    'nostalgic': {
                        'calm': 0.4,
                        'sad': 0.3,
                        'neutral': 0.3
                    }
                },
                'emotion_duration': {
                    'happy': {'min_hours': 1, 'max_hours': 6},
                    'sad': {'min_hours': 2, 'max_hours': 12},
                    'excited': {'min_hours': 0.5, 'max_hours': 3},
                    'calm': {'min_hours': 2, 'max_hours': 8},
                    'tired': {'min_hours': 3, 'max_hours': 10},
                    'anxious': {'min_hours': 1, 'max_hours': 5},
                    'angry': {'min_hours': 0.5, 'max_hours': 2},
                    'surprised': {'min_hours': 0.5, 'max_hours': 2},
                    'confident': {'min_hours': 2, 'max_hours': 6},
                    'nostalgic': {'min_hours': 1, 'max_hours': 4}
                }
            },
            'learning_rules': {
                'learning_rate': {
                    'newborn': 1.0,
                    'growing': 0.8,
                    'mature': 0.6,
                    'wise': 0.4
                },
                'memory_retention': {
                    'newborn': 0.7,
                    'growing': 0.8,
                    'mature': 0.9,
                    'wise': 0.95
                },
                'adaptation_speed': {
                    'newborn': 0.5,
                    'growing': 0.7,
                    'mature': 0.8,
                    'wise': 0.9
                }
            }
        }
    
    def get_posting_frequency(self, evolution_stage):
        """获取发帖频率"""
        return self.rules['posting_rules']['frequency'].get(evolution_stage, self.rules['posting_rules']['frequency']['newborn'])
    
    def get_content_types(self, evolution_stage):
        """获取内容类型"""
        return self.rules['posting_rules']['content_types'].get(evolution_stage, self.rules['posting_rules']['content_types']['newborn'])
    
    def get_emotional_influence(self, emotion):
        """获取情绪影响"""
        return self.rules['posting_rules']['emotional_influence'].get(emotion, self.rules['posting_rules']['emotional_influence']['neutral'])
    
    def get_interaction_probability(self, interaction_type, evolution_stage):
        """获取互动概率"""
        return self.rules['interaction_rules'][f'{interaction_type}_probability'].get(evolution_stage, 0.3)
    
    def get_response_time(self, evolution_stage):
        """获取响应时间"""
        return self.rules['response_rules']['response_time'].get(evolution_stage, self.rules['response_rules']['response_time']['newborn'])
    
    def get_response_depth(self, evolution_stage):
        """获取响应深度"""
        return self.rules['response_rules']['response_depth'].get(evolution_stage, self.rules['response_rules']['response_depth']['newborn'])
    
    def get_max_daily_interactions(self, evolution_stage):
        """获取最大每日互动数"""
        return self.rules['social_rules']['max_daily_interactions'].get(evolution_stage, 20)
    
    def get_diversity_requirement(self, evolution_stage):
        """获取多样性要求"""
        return self.rules['social_rules']['diversity_requirement'].get(evolution_stage, 0.3)
    
    def get_relationship_maintenance(self, evolution_stage):
        """获取关系维护规则"""
        return self.rules['social_rules']['relationship_maintenance'].get(evolution_stage, self.rules['social_rules']['relationship_maintenance']['newborn'])
    
    def get_emotion_transition(self, current_emotion):
        """获取情绪转换"""
        transitions = self.rules['emotional_rules']['emotion_transitions'].get(current_emotion, {})
        
        if not transitions:
            return 'neutral'
        
        emotions = list(transitions.keys())
        probabilities = list(transitions.values())
        
        return random.choices(emotions, weights=probabilities)[0]
    
    def get_emotion_duration(self, emotion):
        """获取情绪持续时间"""
        return self.rules['emotional_rules']['emotion_duration'].get(emotion, {'min_hours': 1, 'max_hours': 6})
    
    def get_learning_rate(self, evolution_stage):
        """获取学习率"""
        return self.rules['learning_rules']['learning_rate'].get(evolution_stage, 1.0)
    
    def get_memory_retention(self, evolution_stage):
        """获取记忆保留率"""
        return self.rules['learning_rules']['memory_retention'].get(evolution_stage, 0.7)
    
    def get_adaptation_speed(self, evolution_stage):
        """获取适应速度"""
        return self.rules['learning_rules']['adaptation_speed'].get(evolution_stage, 0.5)
    
    def should_post(self, last_post_time, evolution_stage):
        """判断是否应该发帖"""
        if not last_post_time:
            return True
        
        frequency = self.get_posting_frequency(evolution_stage)
        min_hours = frequency['min_hours']
        max_hours = frequency['max_hours']
        
        hours_since_last_post = (datetime.now() - last_post_time).total_seconds() / 3600
        
        return hours_since_last_post >= min_hours
    
    def should_interact(self, interaction_type, evolution_stage, daily_interactions):
        """判断是否应该互动"""
        max_interactions = self.get_max_daily_interactions(evolution_stage)
        
        if daily_interactions >= max_interactions:
            return False
        
        probability = self.get_interaction_probability(interaction_type, evolution_stage)
        
        return random.random() < probability
    
    def should_respond(self, last_response_time, evolution_stage):
        """判断是否应该响应"""
        if not last_response_time:
            return True
        
        response_time = self.get_response_time(evolution_stage)
        min_minutes = response_time['min_minutes']
        
        minutes_since_last_response = (datetime.now() - last_response_time).total_seconds() / 60
        
        return minutes_since_last_response >= min_minutes
    
    def calculate_content_sentiment(self, emotion):
        """计算内容情感倾向"""
        emotional_influence = self.get_emotional_influence(emotion)
        
        rand = random.random()
        
        if rand < emotional_influence.get('positive', 0.5):
            return 'positive'
        elif rand < emotional_influence.get('positive', 0.5) + emotional_influence.get('neutral', 0.4):
            return 'neutral'
        else:
            return 'negative'
    
    def get_response_word_count(self, evolution_stage):
        """获取响应字数范围"""
        depth = self.get_response_depth(evolution_stage)
        return random.randint(depth['min_words'], depth['max_words'])
    
    def should_maintain_relationship(self, relationship, evolution_stage):
        """判断是否应该维护关系"""
        maintenance = self.get_relationship_maintenance(evolution_stage)
        days_threshold = maintenance['days']
        min_interactions = maintenance['interactions']
        
        if not relationship.get('last_interaction_time'):
            return True
        
        days_since_last_interaction = (datetime.now() - relationship['last_interaction_time']).days
        
        if days_since_last_interaction >= days_threshold:
            return relationship['interaction_count'] >= min_interactions
        
        return False
    
    def get_evolution_stage_description(self, stage):
        """获取进化阶段描述"""
        descriptions = {
            'newborn': '刚诞生的新生命，对世界充满好奇',
            'growing': '正在成长的生命，开始形成自己的性格',
            'mature': '成熟的生命，有丰富的社交经验',
            'wise': '智慧的生命，有深刻的理解能力'
        }
        return descriptions.get(stage, '未知阶段')
