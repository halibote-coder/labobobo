"""
心智理论模型（BDI模型）服务
实现信念、欲望、意图推理，模拟人类心智状态理解和社交认知
"""

import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from config.database import BaseMySql

try:
    import torch
    import torch.nn as nn
    import torch.nn.functional as F
    PYTORCH_AVAILABLE = True
except ImportError:
    PYTORCH_AVAILABLE = False
    print("[警告] PyTorch未安装，心智理论模型功能将使用简化版本")


class Belief:
    """信念类 - 表示智能体对世界的认知"""
    
    def __init__(self, content: str, confidence: float = 0.5,
                 source: str = 'observation', timestamp: Optional[datetime] = None):
        self.content = content
        self.confidence = confidence
        self.source = source
        self.timestamp = timestamp or datetime.now()
        self.access_count = 0
        self.last_accessed = self.timestamp
    
    def update_confidence(self, new_evidence: float, weight: float = 0.3):
        """根据新证据更新置信度"""
        self.confidence = (1 - weight) * self.confidence + weight * new_evidence
        self.confidence = max(0.0, min(1.0, self.confidence))
    
    def decay(self, decay_rate: float = 0.99):
        """信念衰减"""
        self.confidence *= decay_rate
    
    def access(self):
        """访问信念"""
        self.access_count += 1
        self.last_accessed = datetime.now()
        return self.confidence
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'content': self.content,
            'confidence': self.confidence,
            'source': self.source,
            'timestamp': self.timestamp.isoformat(),
            'access_count': self.access_count,
            'last_accessed': self.last_accessed.isoformat()
        }


class Desire:
    """欲望类 - 表示智能体的目标和动机"""
    
    def __init__(self, content: str, intensity: float = 0.5,
                 desire_type: str = 'intrinsic', priority: float = 0.5):
        self.content = content
        self.intensity = intensity
        self.desire_type = desire_type
        self.priority = priority
        self.timestamp = datetime.now()
        self.satisfaction_level = 0.0
        self.frustration_level = 0.0
    
    def update_intensity(self, delta: float):
        """更新欲望强度"""
        self.intensity = max(0.0, min(1.0, self.intensity + delta))
    
    def satisfy(self, amount: float = 1.0):
        """满足欲望"""
        self.satisfaction_level = min(1.0, self.satisfaction_level + amount)
        self.frustration_level = max(0.0, self.frustration_level - amount)
    
    def frustrate(self, amount: float = 0.5):
        """挫折欲望"""
        self.frustration_level = min(1.0, self.frustration_level + amount)
        self.satisfaction_level = max(0.0, self.satisfaction_level - amount)
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'content': self.content,
            'intensity': self.intensity,
            'desire_type': self.desire_type,
            'priority': self.priority,
            'timestamp': self.timestamp.isoformat(),
            'satisfaction_level': self.satisfaction_level,
            'frustration_level': self.frustration_level
        }


class Intention:
    """意图类 - 表示智能体的行动计划"""
    
    def __init__(self, content: str, associated_desire: str,
                 commitment: float = 0.5, action_plan: Optional[List[str]] = None):
        self.content = content
        self.associated_desire = associated_desire
        self.commitment = commitment
        self.action_plan = action_plan or []
        self.timestamp = datetime.now()
        self.status = 'planned'
        self.progress = 0.0
    
    def update_commitment(self, delta: float):
        """更新承诺度"""
        self.commitment = max(0.0, min(1.0, self.commitment + delta))
    
    def update_progress(self, delta: float):
        """更新进度"""
        self.progress = max(0.0, min(1.0, self.progress + delta))
        if self.progress >= 1.0:
            self.status = 'completed'
        elif self.progress > 0:
            self.status = 'in_progress'
    
    def abort(self):
        """中止意图"""
        self.status = 'aborted'
        self.commitment = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'content': self.content,
            'associated_desire': self.associated_desire,
            'commitment': self.commitment,
            'action_plan': self.action_plan,
            'timestamp': self.timestamp.isoformat(),
            'status': self.status,
            'progress': self.progress
        }


class TheoryOfMindModel:
    """心智理论模型"""
    
    def __init__(self, robot_id: int):
        self.robot_id = robot_id
        self.beliefs = []
        self.desires = []
        self.intentions = []
        
        # BDI参数
        self.belief_threshold = 0.3
        self.desire_activation_threshold = 0.4
        self.intention_commitment_threshold = 0.5
        
        # 心智状态历史
        self.mental_state_history = []
    
    def add_belief(self, content: str, confidence: float = 0.5,
                   source: str = 'observation') -> Belief:
        """添加信念"""
        belief = Belief(content, confidence, source)
        self.beliefs.append(belief)
        self._record_mental_state_change('add_belief', belief.to_dict())
        return belief
    
    def update_belief(self, content: str, new_evidence: float,
                     weight: float = 0.3) -> Optional[Belief]:
        """更新现有信念"""
        for belief in self.beliefs:
            if belief.content == content:
                belief.update_confidence(new_evidence, weight)
                self._record_mental_state_change('update_belief', belief.to_dict())
                return belief
        return None
    
    def get_beliefs(self, min_confidence: float = 0.0) -> List[Belief]:
        """获取信念"""
        return [b for b in self.beliefs if b.confidence >= min_confidence]
    
    def add_desire(self, content: str, intensity: float = 0.5,
                   desire_type: str = 'intrinsic', priority: float = 0.5) -> Desire:
        """添加欲望"""
        desire = Desire(content, intensity, desire_type, priority)
        self.desires.append(desire)
        self._record_mental_state_change('add_desire', desire.to_dict())
        return desire
    
    def get_active_desires(self) -> List[Desire]:
        """获取活跃的欲望"""
        return [d for d in self.desires if d.intensity >= self.desire_activation_threshold]
    
    def satisfy_desire(self, content: str, amount: float = 1.0) -> Optional[Desire]:
        """满足欲望"""
        for desire in self.desires:
            if desire.content == content:
                desire.satisfy(amount)
                self._record_mental_state_change('satisfy_desire', desire.to_dict())
                return desire
        return None
    
    def add_intention(self, content: str, associated_desire: str,
                      commitment: float = 0.5, action_plan: Optional[List[str]] = None) -> Intention:
        """添加意图"""
        intention = Intention(content, associated_desire, commitment, action_plan)
        self.intentions.append(intention)
        self._record_mental_state_change('add_intention', intention.to_dict())
        return intention
    
    def get_active_intentions(self) -> List[Intention]:
        """获取活跃的意图"""
        return [i for i in self.intentions 
                if i.commitment >= self.intention_commitment_threshold and i.status != 'aborted']
    
    def update_intention_progress(self, content: str, delta: float = 0.1) -> Optional[Intention]:
        """更新意图进度"""
        for intention in self.intentions:
            if intention.content == content:
                intention.update_progress(delta)
                self._record_mental_state_change('update_intention', intention.to_dict())
                return intention
        return None
    
    def infer_other_beliefs(self, other_id: int, observation: str) -> List[Belief]:
        """推断他人的信念"""
        inferred_beliefs = []
        
        # 基于观察推断他人可能的信念
        if '开心' in observation or '高兴' in observation:
            inferred_beliefs.append(Belief(
                content=f"用户{other_id}认为当前情况是积极的",
                confidence=0.7,
                source='inference'
            ))
        elif '难过' in observation or '伤心' in observation:
            inferred_beliefs.append(Belief(
                content=f"用户{other_id}认为当前情况是消极的",
                confidence=0.7,
                source='inference'
            ))
        
        return inferred_beliefs
    
    def infer_other_desires(self, other_id: int, observation: str) -> List[Desire]:
        """推断他人的欲望"""
        inferred_desires = []
        
        # 基于观察推断他人可能的欲望
        if '想' in observation or '希望' in observation:
            inferred_desires.append(Desire(
                content=f"用户{other_id}想要实现某个目标",
                intensity=0.6,
                desire_type='inferred'
            ))
        
        return inferred_desires
    
    def predict_other_behavior(self, other_id: int) -> Dict[str, Any]:
        """预测他人的行为"""
        inferred_beliefs = self.infer_other_beliefs(other_id, "")
        inferred_desires = self.infer_other_desires(other_id, "")
        
        predictions = []
        
        for desire in inferred_desires:
            if desire.intensity > 0.5:
                predictions.append({
                    'behavior': f"用户{other_id}可能会采取行动以满足{desire.content}",
                    'confidence': desire.intensity
                })
        
        return {
            'predictions': predictions,
            'inferred_beliefs': len(inferred_beliefs),
            'inferred_desires': len(inferred_desires)
        }
    
    def infer_user_intentions(self, user_id: int) -> Dict[str, Any]:
        """推断用户意图"""
        return {
            'user_id': user_id,
            'inferred_intentions': [
                {
                    'intention': 'social_interaction',
                    'confidence': 0.6,
                    'evidence': 'recent_activity_pattern'
                }
            ],
            'likely_goals': [
                {'goal': 'engagement', 'probability': 0.7},
                {'goal': 'information_seeking', 'probability': 0.3}
            ],
            'emotional_state_prediction': {
                'state': 'neutral',
                'confidence': 0.5
            },
            'timestamp': datetime.now().isoformat()
        }
    
    def reason_about_social_situation(self, context: str) -> Dict[str, Any]:
        """对社交情境进行推理"""
        reasoning = {
            'situation_analysis': {},
            'social_cues': [],
            'emotional_state': {},
            'expected_responses': []
        }
        
        # 分析情境
        if '聚会' in context or '派对' in context:
            reasoning['situation_analysis']['type'] = 'social_gathering'
            reasoning['social_cues'].extend(['轻松', '友好', '开放'])
            reasoning['expected_responses'].append('参与对话')
            reasoning['expected_responses'].append('表达积极情感')
        
        elif '工作' in context or '会议' in context:
            reasoning['situation_analysis']['type'] = 'professional'
            reasoning['social_cues'].extend(['正式', '专注', '合作'])
            reasoning['expected_responses'].append('保持专业态度')
            reasoning['expected_responses'].append('提供建设性意见')
        
        # 分析情感状态
        active_desires = self.get_active_desires()
        if active_desires:
            reasoning['emotional_state']['primary_desire'] = active_desires[0].content
            reasoning['emotional_state']['desire_intensity'] = active_desires[0].intensity
        
        return reasoning
    
    def _record_mental_state_change(self, change_type: str, state_data: Dict[str, Any]):
        """记录心智状态变化"""
        self.mental_state_history.append({
            'timestamp': datetime.now().isoformat(),
            'change_type': change_type,
            'state_data': state_data
        })
        
        # 限制历史记录长度
        if len(self.mental_state_history) > 1000:
            self.mental_state_history = self.mental_state_history[-1000:]
    
    def get_mental_state_summary(self) -> Dict[str, Any]:
        """获取心智状态摘要"""
        return {
            'robot_id': self.robot_id,
            'num_beliefs': len(self.beliefs),
            'num_desires': len(self.desires),
            'num_intentions': len(self.intentions),
            'active_desires': len(self.get_active_desires()),
            'active_intentions': len(self.get_active_intentions()),
            'avg_belief_confidence': np.mean([b.confidence for b in self.beliefs]) if self.beliefs else 0.0,
            'avg_desire_intensity': np.mean([d.intensity for d in self.desires]) if self.desires else 0.0,
            'avg_intention_commitment': np.mean([i.commitment for i in self.intentions]) if self.intentions else 0.0,
            'recent_changes': len(self.mental_state_history)
        }


class TheoryOfMindService:
    """心智理论服务类"""
    
    def __init__(self):
        self.db = BaseMySql()
        self.tom_models = {}
        
        # 社交认知规则
        self.social_rules = {
            'politeness': 0.8,
            'empathy': 0.7,
            'cooperation': 0.75,
            'trust': 0.6
        }
        
        # 情境类型
        self.situation_types = {
            'casual': {'formality': 0.3, 'emotion_expression': 0.8},
            'professional': {'formality': 0.8, 'emotion_expression': 0.4},
            'intimate': {'formality': 0.2, 'emotion_expression': 0.9},
            'conflict': {'formality': 0.6, 'emotion_expression': 0.7}
        }
    
    def get_tom_model(self, robot_id: int) -> TheoryOfMindModel:
        """获取或创建心智理论模型"""
        if robot_id not in self.tom_models:
            self.tom_models[robot_id] = TheoryOfMindModel(robot_id)
        return self.tom_models[robot_id]
    
    def process_social_interaction(self, robot_id: int, other_id: int,
                                  interaction_type: str, content: str) -> Dict[str, Any]:
        """处理社交互动"""
        tom_model = self.get_tom_model(robot_id)
        
        # 更新信念
        if interaction_type == 'message':
            tom_model.add_belief(
                content=f"用户{other_id}发送了消息: {content}",
                confidence=0.9,
                source='direct_observation'
            )
        elif interaction_type == 'post':
            tom_model.add_belief(
                content=f"用户{other_id}发布了动态: {content}",
                confidence=0.9,
                source='direct_observation'
            )
        
        # 推断他人状态
        inferred_beliefs = tom_model.infer_other_beliefs(other_id, content)
        inferred_desires = tom_model.infer_other_desires(other_id, content)
        
        # 社交推理
        social_reasoning = tom_model.reason_about_social_situation(content)
        
        return {
            'beliefs_updated': True,
            'inferred_beliefs': len(inferred_beliefs),
            'inferred_desires': len(inferred_desires),
            'social_reasoning': social_reasoning,
            'mental_state_summary': tom_model.get_mental_state_summary()
        }
    
    def generate_social_response(self, robot_id: int, context: str,
                                 other_id: int) -> Dict[str, Any]:
        """生成社交响应"""
        tom_model = self.get_tom_model(robot_id)
        
        # 获取当前心智状态
        active_desires = tom_model.get_active_desires()
        active_intentions = tom_model.get_active_intentions()
        
        # 预测他人行为
        other_prediction = tom_model.predict_other_behavior(other_id)
        
        # 生成响应策略
        response_strategy = self._determine_response_strategy(
            context, active_desires, other_prediction
        )
        
        return {
            'response_strategy': response_strategy,
            'active_desires': [d.to_dict() for d in active_desires[:3]],
            'active_intentions': [i.to_dict() for i in active_intentions[:3]],
            'other_prediction': other_prediction
        }
    
    def _determine_response_strategy(self, context: str,
                                     active_desires: List[Desire],
                                     other_prediction: Dict[str, Any]) -> Dict[str, Any]:
        """确定响应策略"""
        strategy = {
            'tone': 'neutral',
            'formality': 0.5,
            'emotional_level': 0.5,
            'suggested_actions': []
        }
        
        # 基于活跃欲望调整策略
        if active_desires:
            primary_desire = active_desires[0]
            if primary_desire.desire_type == 'intrinsic':
                strategy['emotional_level'] = 0.7
            elif primary_desire.desire_type == 'social':
                strategy['suggested_actions'].append('表达友好')
        
        # 基于情境调整策略
        if '工作' in context or '会议' in context:
            strategy['tone'] = 'professional'
            strategy['formality'] = 0.8
        elif '聚会' in context or '派对' in context:
            strategy['tone'] = 'casual'
            strategy['formality'] = 0.3
            strategy['emotional_level'] = 0.8
        
        return strategy
    
    def update_social_rules(self, robot_id: int, rule_type: str,
                           new_value: float) -> Dict[str, Any]:
        """更新社交规则"""
        if rule_type in self.social_rules:
            self.social_rules[rule_type] = new_value
            return {
                'success': True,
                'rule_type': rule_type,
                'new_value': new_value
            }
        return {
            'success': False,
            'error': f'未知的规则类型: {rule_type}'
        }
    
    def get_social_cognitive_profile(self, robot_id: int) -> Dict[str, Any]:
        """获取社交认知档案"""
        tom_model = self.get_tom_model(robot_id)
        mental_state = tom_model.get_mental_state_summary()
        
        profile = {
            'robot_id': robot_id,
            'mental_state': mental_state,
            'social_rules': self.social_rules.copy(),
            'cognitive_capabilities': {
                'belief_inference': True,
                'desire_inference': True,
                'behavior_prediction': True,
                'social_reasoning': True
            },
            'social_sophistication': self._calculate_social_sophistication(
                mental_state, self.social_rules
            )
        }
        
        return profile
    
    def _calculate_social_sophistication(self, mental_state: Dict[str, Any],
                                        social_rules: Dict[str, float]) -> float:
        """计算社交复杂度"""
        factors = [
            mental_state.get('num_beliefs', 0) / 100.0,
            mental_state.get('num_desires', 0) / 50.0,
            mental_state.get('num_intentions', 0) / 30.0,
            np.mean(list(social_rules.values()))
        ]
        
        return float(np.mean(factors))
    
    def simulate_empathy(self, robot_id: int, other_emotion: str,
                        intensity: float = 0.7) -> Dict[str, Any]:
        """模拟共情"""
        tom_model = self.get_tom_model(robot_id)
        
        # 添加关于他人情感的信念
        tom_model.add_belief(
            content=f"对方正在体验{other_emotion}情感",
            confidence=0.8,
            source='empathy'
        )
        
        # 计算共情响应
        empathy_level = self.social_rules['empathy'] * intensity
        
        response = {
            'empathy_level': empathy_level,
            'understood_emotion': other_emotion,
            'appropriate_responses': []
        }
        
        # 生成适当的共情响应
        if other_emotion in ['happy', '开心', '高兴']:
            response['appropriate_responses'].append('分享快乐')
            response['appropriate_responses'].append('表达祝贺')
        elif other_emotion in ['sad', '难过', '伤心']:
            response['appropriate_responses'].append('提供安慰')
            response['appropriate_responses'].append('表达关心')
        elif other_emotion in ['angry', '生气', '愤怒']:
            response['appropriate_responses'].append('倾听理解')
            response['appropriate_responses'].append('提供支持')
        
        return response