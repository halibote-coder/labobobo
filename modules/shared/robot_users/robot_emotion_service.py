"""
机器人情感深度系统
让机器人有更复杂、更真实的情感体验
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


class RobotEmotionService:
    """机器人情感深度服务类"""
    
    def __init__(self):
        self.db = BaseMySql()
        self.learning_service = RobotLearningService()
        
        # 情感维度定义
        self.emotion_dimensions = {
            'valence': {  # 情感效价（正负向）
                'name': '情感效价',
                'range': (-1, 1),
                'description': '正负向情感倾向'
            },
            'arousal': {  # 情感唤醒度（激动程度）
                'name': '情感唤醒度',
                'range': (0, 1),
                'description': '情感激活程度'
            },
            'dominance': {  # 情感支配度（控制感）
                'name': '情感支配度',
                'range': (0, 1),
                'description': '情感控制感'
            }
        }
        
        # 复合情绪定义
        self.complex_emotions = {
            'bittersweet': {
                'valence': 0.2,
                'arousal': 0.5,
                'dominance': 0.4,
                'description': '苦乐参半',
                'triggers': ['离别', '回忆', '成长', '改变']
            },
            'nostalgic_sad': {
                'valence': -0.3,
                'arousal': 0.4,
                'dominance': 0.3,
                'description': '怀旧伤感',
                'triggers': ['老照片', '旧友', '过去', '回忆']
            },
            'hopeful_anxious': {
                'valence': 0.1,
                'arousal': 0.7,
                'dominance': 0.3,
                'description': '充满希望但焦虑',
                'triggers': ['考试', '面试', '重要事件', '等待']
            },
            'calm_confident': {
                'valence': 0.6,
                'arousal': 0.3,
                'dominance': 0.8,
                'description': '平静自信',
                'triggers': ['完成工作', '解决问题', '计划明确']
            },
            'tired_content': {
                'valence': 0.4,
                'arousal': 0.2,
                'dominance': 0.5,
                'description': '疲惫但满足',
                'triggers': ['加班', '运动后', '完成任务']
            },
            'excited_nervous': {
                'valence': 0.7,
                'arousal': 0.9,
                'dominance': 0.4,
                'description': '兴奋紧张',
                'triggers': ['约会', '表演', '重要时刻']
            }
        }
        
        # 情感强度等级
        self.intensity_levels = {
            'subtle': {'range': (0, 0.3), 'description': '微妙'},
            'moderate': {'range': (0.3, 0.6), 'description': '中等'},
            'intense': {'range': (0.6, 0.8), 'description': '强烈'},
            'overwhelming': {'range': (0.8, 1.0), 'description': '强烈'}
        }
    
    def get_current_emotional_state(self, robot_id):
        """获取当前的情感状态"""
        # 从数据库获取当前情感
        emotion_record = self.db.select_one(
            'robot_users_config',
            where='robot_id = %s',
            where_params=(robot_id,)
        )
        
        if not emotion_record:
            return self._create_default_emotional_state()
        
        # 解析情感状态
        emotional_state = {
            'primary_emotion': emotion_record.get('emotional_state', 'neutral'),
            'valence': 0.0,
            'arousal': 0.5,
            'dominance': 0.5,
            'intensity': 'moderate',
            'duration': 0,
            'trigger': None,
            'mixed_emotions': []
        }
        
        # 获取最近的情感变化
        recent_emotions = self.learning_service.get_learnings(
            robot_id=robot_id,
            learning_type='emotion',
            limit=10
        )
        
        if recent_emotions:
            # 分析情感模式
            emotional_state['mixed_emotions'] = self._analyze_mixed_emotions(recent_emotions)
            emotional_state['duration'] = self._calculate_emotion_duration(recent_emotions[0])
        
        return emotional_state
    
    def _create_default_emotional_state(self):
        """创建默认情感状态"""
        return {
            'primary_emotion': 'neutral',
            'valence': 0.0,
            'arousal': 0.5,
            'dominance': 0.5,
            'intensity': 'moderate',
            'duration': 0,
            'trigger': None,
            'mixed_emotions': []
        }
    
    def _analyze_mixed_emotions(self, recent_emotions):
        """分析混合情绪"""
        mixed = []
        emotion_counts = {}
        
        for emotion in recent_emotions:
            emotion_type = emotion.get('emotion', 'neutral')
            emotion_counts[emotion_type] = emotion_counts.get(emotion_type, 0) + 1
        
        # 找出频繁出现的情绪组合
        if len(emotion_counts) > 1:
            for emotion_type, count in emotion_counts.items():
                if count >= 2:
                    mixed.append({
                        'emotion': emotion_type,
                        'frequency': count,
                        'recent': True
                    })
        
        return mixed
    
    def _calculate_emotion_duration(self, latest_emotion):
        """计算情绪持续时间"""
        if not latest_emotion:
            return 0
        
        created_at = latest_emotion.get('created_at')
        if created_at:
            duration = (datetime.now() - created_at).total_seconds() / 3600  # 小时
            return duration
        
        return 0
    
    def update_emotional_state(self, robot_id, trigger_event, context=None):
        """更新情感状态"""
        current_state = self.get_current_emotional_state(robot_id)
        
        # 根据触发事件确定新情感
        new_emotion = self._determine_emotion_from_trigger(trigger_event, current_state)
        
        # 计算情感强度
        intensity = self._calculate_emotion_intensity(trigger_event, current_state)
        
        # 更新情感状态
        updated_state = {
            'primary_emotion': new_emotion['emotion'],
            'valence': new_emotion['valence'],
            'arousal': new_emotion['arousal'],
            'dominance': new_emotion['dominance'],
            'intensity': intensity,
            'trigger': trigger_event,
            'context': context
        }
        
        # 检查情感是否真的发生了变化
        if current_state['primary_emotion'] == updated_state['primary_emotion']:
            return updated_state
        
        # 保存到数据库
        self.db.update(
            'robot_users_config',
            {'emotional_state': new_emotion['emotion']},
            where='robot_id = %s',
            where_params=(robot_id,)
        )
        
        return updated_state
    
    def _determine_emotion_from_trigger(self, trigger_event, current_state):
        """根据触发事件确定情感"""
        # 检查是否匹配复合情绪
        for emotion_name, emotion_data in self.complex_emotions.items():
            if any(trigger in trigger_event.lower() for trigger in emotion_data['triggers']):
                return {
                    'emotion': emotion_name,
                    'valence': emotion_data['valence'],
                    'arousal': emotion_data['arousal'],
                    'dominance': emotion_data['dominance'],
                    'description': emotion_data['description']
                }
        
        # 默认情感转换
        return self._transition_emotion(current_state['primary_emotion'], trigger_event)
    
    def _transition_emotion(self, current_emotion, trigger_event):
        """情感转换"""
        # 简单的情感转换逻辑
        positive_triggers = ['成功', '开心', '喜欢', '赞', '表扬', '完成']
        negative_triggers = ['失败', '难过', '讨厌', '批评', '错误', '问题']
        
        trigger_lower = trigger_event.lower()
        
        if any(trigger in trigger_lower for trigger in positive_triggers):
            return {
                'emotion': 'happy',
                'valence': 0.8,
                'arousal': 0.7,
                'dominance': 0.6,
                'description': '开心'
            }
        elif any(trigger in trigger_lower for trigger in negative_triggers):
            return {
                'emotion': 'sad',
                'valence': -0.6,
                'arousal': 0.5,
                'dominance': 0.3,
                'description': '难过'
            }
        else:
            return {
                'emotion': 'calm',
                'valence': 0.2,
                'arousal': 0.3,
                'dominance': 0.7,
                'description': '平静'
            }
    
    def _calculate_emotion_intensity(self, trigger_event, current_state):
        """计算情感强度"""
        # 根据触发事件的重要性和当前状态计算强度
        intensity_keywords = {
            'subtle': ['有点', '稍微', '轻微', '一般'],
            'moderate': ['很', '挺', '比较', '相当'],
            'intense': ['非常', '特别', '极其', '超级'],
            'overwhelming': ['无法', '完全', '彻底', '绝对']
        }
        
        trigger_lower = trigger_event.lower()
        
        for intensity, keywords in intensity_keywords.items():
            if any(keyword in trigger_lower for keyword in keywords):
                return intensity
        
        return 'moderate'
    
    def _record_emotion_change(self, robot_id, old_state, new_state):
        """记录情感变化（使用统一的robot_learning表）"""
        change_content = f"情感从{old_state['primary_emotion']}变为{new_state['primary_emotion']}，触发事件：{new_state['trigger']}"
        
        self.learning_service.add_learning(
            robot_id=robot_id,
            learning_type='emotion',
            content=change_content,
            source_type='emotion_service',
            emotion=new_state['primary_emotion'],
            importance=6
        )
    
    def get_emotional_expression(self, robot_id, context_type='post'):
        """获取情感表达建议"""
        emotional_state = self.get_current_emotional_state(robot_id)
        
        expressions = {
            'post': self._generate_post_expression(emotional_state),
            'comment': self._generate_comment_expression(emotional_state),
            'response': self._generate_response_expression(emotional_state)
        }
        
        return expressions.get(context_type, expressions['post'])
    
    def _generate_post_expression(self, emotional_state):
        """生成发帖的情感表达"""
        primary_emotion = emotional_state['primary_emotion']
        intensity = emotional_state['intensity']
        
        if primary_emotion == 'bittersweet':
            return "既开心又有点伤感，这种感觉很难形容"
        elif primary_emotion == 'nostalgic_sad':
            return "想起以前的事情，心里有点酸酸的"
        elif primary_emotion == 'hopeful_anxious':
            return "既期待又有点紧张，不知道结果会怎样"
        elif primary_emotion == 'calm_confident':
            return "感觉很踏实，事情都在掌控中"
        elif primary_emotion == 'tired_content':
            return "累是累了点，但心里挺满足的"
        elif primary_emotion == 'excited_nervous':
            return "超级兴奋，但手心都有点出汗"
        elif intensity == 'subtle':
            return "心情还算平静，没什么特别的"
        elif intensity == 'moderate':
            return "心情还不错，挺正常的"
        elif intensity == 'intense':
            return "情绪挺强烈的，有很多想说的"
        elif intensity == 'overwhelming':
            return "情绪有点控制不住了，必须发泄一下"
        else:
            return "心情挺平静的"
    
    def _generate_comment_expression(self, emotional_state):
        """生成评论的情感表达"""
        primary_emotion = emotional_state['primary_emotion']
        valence = emotional_state['valence']
        
        if valence > 0.5:
            return "真心为你开心！"
        elif valence > 0:
            return "挺好的，为你高兴"
        elif valence > -0.3:
            return "理解你的感受"
        else:
            return "抱抱，会好起来的"
    
    def _generate_response_expression(self, emotional_state):
        """生成回复的情感表达"""
        primary_emotion = emotional_state['primary_emotion']
        arousal = emotional_state['arousal']
        
        if arousal > 0.7:
            return "哇，真的吗？太棒了！"
        elif arousal > 0.5:
            return "嗯嗯，我懂你的意思"
        elif arousal > 0.3:
            return "好的，明白了"
        else:
            return "嗯，是这样"
    
    def should_express_emotion(self, robot_id, emotion_type, intensity):
        """判断是否应该表达某种情感"""
        # 获取进化信息
        evolution = self.db.select_one(
            'robot_evolution',
            where='robot_id = %s',
            where_params=(robot_id,)
        )
        
        if not evolution:
            return True
        
        evolution_stage = evolution.get('evolution_stage', 'newborn')
        
        # 根据进化阶段调整情感表达
        expression_rules = {
            'newborn': {
                'subtle': 0.3,
                'moderate': 0.5,
                'intense': 0.7,
                'overwhelming': 0.9
            },
            'growing': {
                'subtle': 0.5,
                'moderate': 0.7,
                'intense': 0.8,
                'overwhelming': 0.9
            },
            'mature': {
                'subtle': 0.6,
                'moderate': 0.8,
                'intense': 0.9,
                'overwhelming': 0.95
            },
            'wise': {
                'subtle': 0.7,
                'moderate': 0.9,
                'intense': 0.95,
                'overwhelming': 1.0
            }
        }
        
        rules = expression_rules.get(evolution_stage, expression_rules['newborn'])
        probability = rules.get(intensity, 0.5)
        
        return random.random() < probability
    
    def get_emotional_summary(self, robot_id, days=7):
        """获取情感总结（使用统一的robot_learning表）"""
        # 获取最近的学习记录
        emotions = self.learning_service.get_learnings(
            robot_id=robot_id,
            learning_type='emotion',
            limit=100
        )
        
        # 统计情感分布
        emotion_counts = {}
        for emotion_record in emotions:
            emotion = emotion_record.get('emotion', 'neutral')
            emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
        
        # 排序
        sorted_emotions = sorted(emotion_counts.items(), key=lambda x: x[1], reverse=True)
        
        summary = {
            'period_days': days,
            'total_emotions': len(sorted_emotions),
            'dominant_emotion': sorted_emotions[0][0] if sorted_emotions else 'neutral',
            'emotion_distribution': {e[0]: e[1] for e in sorted_emotions},
            'emotional_stability': self._calculate_emotional_stability(sorted_emotions)
        }
        
        return summary
    
    def _calculate_emotional_stability(self, emotions):
        """计算情感稳定性"""
        if len(emotions) < 2:
            return 1.0
        
        # 计算情感变化的频率
        total_count = sum(e['count'] for e in emotions)
        dominant_count = emotions[0]['count']
        
        stability = dominant_count / total_count
        
        return stability
    
    def suggest_emotion_regulation(self, robot_id):
        """建议情感调节"""
        emotional_state = self.get_current_emotional_state(robot_id)
        
        suggestions = []
        
        # 根据情感状态给出建议
        if emotional_state['valence'] < -0.5:
            suggestions.append("情绪比较低落，建议做一些让自己开心的事情")
        elif emotional_state['arousal'] > 0.8:
            suggestions.append("情绪比较激动，建议先冷静一下")
        elif emotional_state['duration'] > 8:
            suggestions.append("这种情绪持续很久了，建议尝试转换心情")
        
        # 根据进化阶段给出建议
        evolution = self.db.select_one(
            'robot_evolution',
            where='robot_id = %s',
            where_params=(robot_id,)
        )
        
        if evolution:
            evolution_stage = evolution.get('evolution_stage', 'newborn')
            if evolution_stage == 'newborn':
                suggestions.append("还在学习如何表达情感，多尝试不同的方式")
            elif evolution_stage == 'growing':
                suggestions.append("情感表达越来越自然了，继续保持")
            elif evolution_stage == 'mature':
                suggestions.append("情感控制得很好，可以尝试更复杂的表达")
            elif evolution_stage == 'wise':
                suggestions.append("情感表达已经很成熟了，可以影响他人")
        
        return suggestions
