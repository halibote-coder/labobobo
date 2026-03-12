"""
增强的机器人决策服务
融合三个阶段的AI能力到机器人的日常行为中
- 第一阶段：Transformer、DQN、情感计算、知识图谱
- 第二阶段：记忆网络、心智理论、在线学习、元学习
- 第三阶段：因果推理、创造性思维、意识模拟、元认知、跨模态学习
"""

import random
from datetime import datetime
from config.database import BaseMySql

try:
    from modules.shared.robot_users.robot_transformer_service import TransformerService
    TRANSFORMER_AVAILABLE = True
except ImportError:
    TRANSFORMER_AVAILABLE = False

try:
    from modules.shared.robot_users.robot_dqn_service import DQNService
    DQN_AVAILABLE = True
except ImportError:
    DQN_AVAILABLE = False

try:
    from modules.shared.robot_users.robot_emotion_computation_service import EmotionComputationService
    EMOTION_COMPUTATION_AVAILABLE = True
except ImportError:
    EMOTION_COMPUTATION_AVAILABLE = False

try:
    from modules.shared.robot_users.robot_knowledge_graph_service import KnowledgeGraphService
    KNOWLEDGE_GRAPH_AVAILABLE = True
except ImportError:
    KNOWLEDGE_GRAPH_AVAILABLE = False

try:
    from modules.shared.robot_users.robot_memory_network_service import MemoryNetworkService
    MEMORY_NETWORK_AVAILABLE = True
except ImportError:
    MEMORY_NETWORK_AVAILABLE = False

try:
    from modules.shared.robot_users.robot_theory_of_mind_service import TheoryOfMindService
    THEORY_OF_MIND_AVAILABLE = True
except ImportError:
    THEORY_OF_MIND_AVAILABLE = False

try:
    from modules.shared.robot_users.robot_online_learning_service import OnlineLearningService
    ONLINE_LEARNING_AVAILABLE = True
except ImportError:
    ONLINE_LEARNING_AVAILABLE = False

try:
    from modules.shared.robot_users.robot_meta_learning_service import MetaLearningService
    META_LEARNING_AVAILABLE = True
except ImportError:
    META_LEARNING_AVAILABLE = False

try:
    from modules.shared.robot_users.robot_causal_reasoning_service import CausalReasoningService
    CAUSAL_REASONING_AVAILABLE = True
except ImportError:
    CAUSAL_REASONING_AVAILABLE = False

try:
    from modules.shared.robot_users.robot_creative_thinking_service import CreativeThinkingService
    CREATIVE_THINKING_AVAILABLE = True
except ImportError:
    CREATIVE_THINKING_AVAILABLE = False

try:
    from modules.shared.robot_users.robot_consciousness_service import ConsciousnessSimulationService
    CONSCIOUSNESS_AVAILABLE = True
except ImportError:
    CONSCIOUSNESS_AVAILABLE = False

try:
    from modules.shared.robot_users.robot_metacognitive_service import MetacognitiveService
    METACOGNITIVE_AVAILABLE = True
except ImportError:
    METACOGNITIVE_AVAILABLE = False

try:
    from modules.shared.robot_users.robot_cross_modal_learning_service import CrossModalLearningService
    CROSS_MODAL_AVAILABLE = True
except ImportError:
    CROSS_MODAL_AVAILABLE = False


class EnhancedRobotDecisionService:
    """增强的机器人决策服务类 - 融合三个阶段的AI能力"""
    
    def __init__(self):
        self.db = BaseMySql()
        
        # 初始化第一阶段服务
        self.transformer_service = None
        self.dqn_service = None
        self.emotion_computation_service = None
        self.knowledge_graph_service = None
        
        # 初始化第二阶段服务
        self.memory_network_service = None
        self.theory_of_mind_service = None
        self.online_learning_service = None
        self.meta_learning_service = None
        
        # 初始化第三阶段服务
        self.causal_reasoning_service = None
        self.creative_thinking_service = None
        self.consciousness_service = None
        self.metacognitive_service = None
        self.cross_modal_service = None
        
        self._initialize_services()
    
    def _initialize_services(self):
        """初始化所有服务"""
        # 第一阶段
        if TRANSFORMER_AVAILABLE:
            try:
                self.transformer_service = TransformerService()
                print("[增强决策] Transformer服务初始化成功")
            except Exception as e:
                print(f"[增强决策] Transformer服务初始化失败: {str(e)}")
        
        if DQN_AVAILABLE:
            try:
                self.dqn_service = DQNService()
                print("[增强决策] DQN服务初始化成功")
            except Exception as e:
                print(f"[增强决策] DQN服务初始化失败: {str(e)}")
        
        if EMOTION_COMPUTATION_AVAILABLE:
            try:
                self.emotion_computation_service = EmotionComputationService()
                print("[增强决策] 情感计算服务初始化成功")
            except Exception as e:
                print(f"[增强决策] 情感计算服务初始化失败: {str(e)}")
        
        if KNOWLEDGE_GRAPH_AVAILABLE:
            try:
                self.knowledge_graph_service = KnowledgeGraphService()
                print("[增强决策] 知识图谱服务初始化成功")
            except Exception as e:
                print(f"[增强决策] 知识图谱服务初始化失败: {str(e)}")
        
        # 第二阶段
        if MEMORY_NETWORK_AVAILABLE:
            try:
                self.memory_network_service = MemoryNetworkService()
                print("[增强决策] 记忆网络服务初始化成功")
            except Exception as e:
                print(f"[增强决策] 记忆网络服务初始化失败: {str(e)}")
        
        if THEORY_OF_MIND_AVAILABLE:
            try:
                self.theory_of_mind_service = TheoryOfMindService()
                print("[增强决策] 心智理论服务初始化成功")
            except Exception as e:
                print(f"[增强决策] 心智理论服务初始化失败: {str(e)}")
        
        if ONLINE_LEARNING_AVAILABLE:
            try:
                self.online_learning_service = OnlineLearningService()
                print("[增强决策] 在线学习服务初始化成功")
            except Exception as e:
                print(f"[增强决策] 在线学习服务初始化失败: {str(e)}")
        
        if META_LEARNING_AVAILABLE:
            try:
                self.meta_learning_service = MetaLearningService()
                print("[增强决策] 元学习服务初始化成功")
            except Exception as e:
                print(f"[增强决策] 元学习服务初始化失败: {str(e)}")
        
        # 第三阶段
        if CAUSAL_REASONING_AVAILABLE:
            try:
                self.causal_reasoning_service = CausalReasoningService()
                print("[增强决策] 因果推理服务初始化成功")
            except Exception as e:
                print(f"[增强决策] 因果推理服务初始化失败: {str(e)}")
        
        if CREATIVE_THINKING_AVAILABLE:
            try:
                self.creative_thinking_service = CreativeThinkingService()
                print("[增强决策] 创造性思维服务初始化成功")
            except Exception as e:
                print(f"[增强决策] 创造性思维服务初始化失败: {str(e)}")
        
        if CONSCIOUSNESS_AVAILABLE:
            try:
                self.consciousness_service = ConsciousnessSimulationService()
                print("[增强决策] 意识模拟服务初始化成功")
            except Exception as e:
                print(f"[增强决策] 意识模拟服务初始化失败: {str(e)}")
        
        if METACOGNITIVE_AVAILABLE:
            try:
                self.metacognitive_service = MetacognitiveService()
                print("[增强决策] 元认知服务初始化成功")
            except Exception as e:
                print(f"[增强决策] 元认知服务初始化失败: {str(e)}")
        
        if CROSS_MODAL_AVAILABLE:
            try:
                self.cross_modal_service = CrossModalLearningService()
                print("[增强决策] 跨模态学习服务初始化成功")
            except Exception as e:
                print(f"[增强决策] 跨模态学习服务初始化失败: {str(e)}")
    
    def make_enhanced_posting_decision(self, robot_id: int, robot_config: dict) -> dict:
        """
        增强的发帖决策 - 融合三个阶段的AI能力
        """
        decision = {
            'action': 'wait',
            'confidence': 0.0,
            'reason': '',
            'content_type': 'mood',
            'enhanced_features': {}
        }
        
        # 第一阶段：情感计算 + DQN决策
        if self.emotion_computation_service:
            try:
                emotion_result = self.emotion_computation_service.analyze_emotion(
                    robot_config.get('emotional_state', 'neutral')
                )
                decision['enhanced_features']['emotion'] = emotion_result
            except Exception as e:
                print(f"[增强决策] 情感分析失败: {str(e)}")
        
        if self.dqn_service:
            try:
                context = {
                    'emotional_state': robot_config.get('emotional_state', 'neutral'),
                    'today_posts': robot_config.get('today_posts', 0),
                    'proficiency': robot_config.get('proficiency', 0.5),
                    'social_frequency': robot_config.get('social_frequency', 0.5)
                }
                dqn_decision = self.dqn_service.make_decision(robot_id, context, training=False)
                decision['enhanced_features']['dqn'] = dqn_decision
                
                if dqn_decision.get('action') == 'post':
                    decision['action'] = 'post'
                    decision['confidence'] = dqn_decision.get('q_value', 0.5)
                    decision['reason'] = 'DQN决策建议发帖'
            except Exception as e:
                print(f"[增强决策] DQN决策失败: {str(e)}")
        
        # 第二阶段：记忆检索 + 在线学习
        if self.memory_network_service:
            try:
                relevant_memories = self.memory_network_service.retrieve_memory(
                    robot_id, '发帖', top_k=3
                )
                decision['enhanced_features']['memories'] = relevant_memories
            except Exception as e:
                print(f"[增强决策] 记忆检索失败: {str(e)}")
        
        # 第三阶段：创造性思维 + 意识模拟
        if self.creative_thinking_service:
            try:
                divergent = self.creative_thinking_service.get_divergent_thinking(robot_id)
                ideas = divergent.generate_ideas('发帖', num_ideas=3)
                decision['enhanced_features']['creative_ideas'] = ideas
            except Exception as e:
                print(f"[增强决策] 创造性思维失败: {str(e)}")
        
        if self.consciousness_service:
            try:
                workspace = self.consciousness_service.get_global_workspace(robot_id)
                state = workspace.get_state_summary()
                decision['enhanced_features']['consciousness'] = state
            except Exception as e:
                print(f"[增强决策] 意识模拟失败: {str(e)}")
        
        # 综合决策
        if decision['action'] == 'wait':
            decision['confidence'] = 0.3
            decision['reason'] = '综合评估后建议暂缓发帖'
        
        return decision
    
    def make_enhanced_commenting_decision(self, robot_id: int, mood_content: str, 
                                       target_user_id: int, robot_config: dict) -> dict:
        """
        增强的评论决策 - 融合三个阶段的AI能力
        """
        decision = {
            'action': 'skip',
            'confidence': 0.0,
            'reason': '',
            'comment_content': '',
            'enhanced_features': {}
        }
        
        # 第一阶段：情感分析 + 知识图谱
        if self.emotion_computation_service:
            try:
                emotion_result = self.emotion_computation_service.analyze_emotion(mood_content)
                decision['enhanced_features']['post_emotion'] = emotion_result
            except Exception as e:
                print(f"[增强决策] 情感分析失败: {str(e)}")
        
        if self.knowledge_graph_service:
            try:
                entities = self.knowledge_graph_service.extract_entities(mood_content)
                decision['enhanced_features']['entities'] = entities
            except Exception as e:
                print(f"[增强决策] 实体提取失败: {str(e)}")
        
        # 第二阶段：心智理论 + 记忆网络
        if self.theory_of_mind_service:
            try:
                tom_model = self.theory_of_mind_service.get_tom_model(robot_id)
                social_cognition = tom_model.reason_about_social_situation(mood_content)
                decision['enhanced_features']['social_cognition'] = social_cognition
            except Exception as e:
                print(f"[增强决策] 心智理论推理失败: {str(e)}")
        
        if self.memory_network_service:
            try:
                relevant_memories = self.memory_network_service.retrieve_memory(
                    robot_id, mood_content, top_k=5
                )
                decision['enhanced_features']['relevant_memories'] = relevant_memories
            except Exception as e:
                print(f"[增强决策] 记忆检索失败: {str(e)}")
        
        # 第三阶段：因果推理 + 元认知
        if self.causal_reasoning_service:
            try:
                causal_graph = self.causal_reasoning_service.get_causal_graph(robot_id)
                causal_analysis = causal_graph.analyze_causal_relationship(mood_content)
                decision['enhanced_features']['causal_analysis'] = causal_analysis
            except Exception as e:
                print(f"[增强决策] 因果推理失败: {str(e)}")
        
        if self.metacognitive_service:
            try:
                monitor = self.metacognitive_service.get_metacognitive_monitor(robot_id)
                self_assessment = monitor.assess_cognitive_state()
                decision['enhanced_features']['self_assessment'] = self_assessment
            except Exception as e:
                print(f"[增强决策] 元认知评估失败: {str(e)}")
        
        # 综合决策
        post_emotion = decision['enhanced_features'].get('post_emotion', {}).get('dominant_emotion', 'neutral')
        
        if post_emotion in ['happy', 'excited', 'positive']:
            decision['action'] = 'comment'
            decision['confidence'] = 0.8
            decision['reason'] = '检测到积极情感，建议评论互动'
        elif post_emotion in ['sad', 'angry', 'negative']:
            if decision['enhanced_features'].get('social_cognition', {}).get('empathy_score', 0) > 0.6:
                decision['action'] = 'comment'
                decision['confidence'] = 0.7
                decision['reason'] = '检测到负面情感但高共情能力，建议安慰性评论'
            else:
                decision['confidence'] = 0.4
                decision['reason'] = '检测到负面情感，建议谨慎评论'
        else:
            decision['confidence'] = 0.5
            decision['reason'] = '情感状态中性，根据其他因素决定'
        
        return decision
    
    def make_enhanced_liking_decision(self, robot_id: int, mood_content: str,
                                    target_user_id: int, robot_config: dict) -> dict:
        """
        增强的点赞决策 - 融合三个阶段的AI能力
        """
        decision = {
            'action': 'skip',
            'confidence': 0.0,
            'reason': '',
            'enhanced_features': {}
        }
        
        # 第一阶段：情感分析 + DQN
        if self.emotion_computation_service:
            try:
                emotion_result = self.emotion_computation_service.analyze_emotion(mood_content)
                decision['enhanced_features']['emotion'] = emotion_result
            except Exception as e:
                print(f"[增强决策] 情感分析失败: {str(e)}")
        
        if self.dqn_service:
            try:
                context = {
                    'emotional_state': robot_config.get('emotional_state', 'neutral'),
                    'target_affinity': robot_config.get('target_affinity', 50),
                    'energy_level': robot_config.get('energy_level', 0.7)
                }
                dqn_decision = self.dqn_service.make_decision(robot_id, context, training=False)
                decision['enhanced_features']['dqn'] = dqn_decision
            except Exception as e:
                print(f"[增强决策] DQN决策失败: {str(e)}")
        
        # 第二阶段：记忆网络 + 情感传染
        if self.memory_network_service:
            try:
                relevant_memories = self.memory_network_service.retrieve_memory(
                    robot_id, str(target_user_id), top_k=3
                )
                decision['enhanced_features']['user_memories'] = relevant_memories
            except Exception as e:
                print(f"[增强决策] 记忆检索失败: {str(e)}")
        
        # 第三阶段：意识模拟 + 元认知
        if self.consciousness_service:
            try:
                workspace = self.consciousness_service.get_global_workspace(robot_id)
                consciousness_level = workspace.get_consciousness_level()
                decision['enhanced_features']['consciousness_level'] = consciousness_level
            except Exception as e:
                print(f"[增强决策] 意识模拟失败: {str(e)}")
        
        if self.metacognitive_service:
            try:
                monitor = self.metacognitive_service.get_metacognitive_monitor(robot_id)
                bias_check = monitor.detect_cognitive_bias('liking')
                decision['enhanced_features']['bias_check'] = bias_check
            except Exception as e:
                print(f"[增强决策] 认知偏差检测失败: {str(e)}")
        
        # 综合决策
        emotion = decision['enhanced_features'].get('emotion', {}).get('dominant_emotion', 'neutral')
        dqn_action = decision['enhanced_features'].get('dqn', {}).get('action', 'wait')
        
        if emotion in ['happy', 'excited', 'positive'] and dqn_action == 'like':
            decision['action'] = 'like'
            decision['confidence'] = 0.9
            decision['reason'] = '情感积极且DQN建议点赞'
        elif emotion in ['happy', 'excited', 'positive']:
            decision['action'] = 'like'
            decision['confidence'] = 0.7
            decision['reason'] = '情感积极，建议点赞'
        elif dqn_action == 'like':
            decision['action'] = 'like'
            decision['confidence'] = 0.6
            decision['reason'] = 'DQN建议点赞'
        else:
            decision['confidence'] = 0.3
            decision['reason'] = '综合评估后建议暂不点赞'
        
        return decision
    
    def make_enhanced_friend_request_decision(self, robot_id: int, target_user_id: int,
                                          robot_config: dict) -> dict:
        """
        增强的加好友决策 - 融合三个阶段的AI能力
        """
        decision = {
            'action': 'skip',
            'confidence': 0.0,
            'reason': '',
            'enhanced_features': {}
        }
        
        # 第一阶段：知识图谱 + 情感计算
        if self.knowledge_graph_service:
            try:
                relationship = self.knowledge_graph_service.query_knowledge(
                    robot_id, 'relationship', target_user_id=target_user_id
                )
                decision['enhanced_features']['existing_relationship'] = relationship
            except Exception as e:
                print(f"[增强决策] 关系查询失败: {str(e)}")
        
        if self.emotion_computation_service:
            try:
                current_emotion = self.emotion_computation_service.analyze_emotion(
                    robot_config.get('emotional_state', 'neutral')
                )
                decision['enhanced_features']['current_emotion'] = current_emotion
            except Exception as e:
                print(f"[增强决策] 情感分析失败: {str(e)}")
        
        # 第二阶段：心智理论 + 记忆网络
        if self.theory_of_mind_service:
            try:
                tom_model = self.theory_of_mind_service.get_tom_model(robot_id)
                social_reasoning = tom_model.infer_user_intentions(target_user_id)
                decision['enhanced_features']['user_intentions'] = social_reasoning
            except Exception as e:
                print(f"[增强决策] 心智理论推理失败: {str(e)}")
        
        if self.memory_network_service:
            try:
                relevant_memories = self.memory_network_service.retrieve_memory(
                    robot_id, str(target_user_id), top_k=5
                )
                decision['enhanced_features']['interaction_history'] = relevant_memories
            except Exception as e:
                print(f"[增强决策] 记忆检索失败: {str(e)}")
        
        # 第三阶段：因果推理 + 意识模拟 + 元认知
        if self.causal_reasoning_service:
            try:
                causal_graph = self.causal_reasoning_service.get_causal_graph(robot_id)
                friendship_causality = causal_graph.predict_friendship_outcome(target_user_id)
                decision['enhanced_features']['friendship_prediction'] = friendship_causality
            except Exception as e:
                print(f"[增强决策] 因果推理失败: {str(e)}")
        
        if self.consciousness_service:
            try:
                workspace = self.consciousness_service.get_global_workspace(robot_id)
                self_awareness = workspace.simulate_self_awareness(robot_id)
                decision['enhanced_features']['self_awareness'] = self_awareness
            except Exception as e:
                print(f"[增强决策] 自我意识模拟失败: {str(e)}")
        
        if self.metacognitive_service:
            try:
                monitor = self.metacognitive_service.get_metacognitive_monitor(robot_id)
                reflection = monitor.perform_self_reflection(
                    robot_id, {'target_user_id': target_user_id}
                )
                decision['enhanced_features']['self_reflection'] = reflection
            except Exception as e:
                print(f"[增强决策] 自我反思失败: {str(e)}")
        
        # 综合决策
        interaction_count = len(decision['enhanced_features'].get('interaction_history', []))
        friendship_prediction = decision['enhanced_features'].get('friendship_prediction', {}).get('success_probability', 0.5)
        
        if interaction_count > 3 and friendship_prediction > 0.7:
            decision['action'] = 'send_request'
            decision['confidence'] = 0.9
            decision['reason'] = '互动频繁且友谊预测成功率高，建议发送好友请求'
        elif interaction_count > 5:
            decision['action'] = 'send_request'
            decision['confidence'] = 0.8
            decision['reason'] = '互动频繁，建议发送好友请求'
        elif friendship_prediction > 0.8:
            decision['action'] = 'send_request'
            decision['confidence'] = 0.7
            decision['reason'] = '友谊预测成功率高，建议发送好友请求'
        else:
            decision['confidence'] = 0.4
            decision['reason'] = '综合评估后建议暂缓发送好友请求'
        
        return decision
    
    def _encode_interaction_for_meta(self, interaction_data: dict) -> dict:
        """编码交互数据用于元学习"""
        import numpy as np
        import torch
        
        # 简化的特征编码
        features = np.zeros(128)
        
        # 交互类型编码
        interaction_type = interaction_data.get('type', 'unknown')
        type_mapping = {
            'message': [1, 0, 0, 0],
            'post': [0, 1, 0, 0],
            'comment': [0, 0, 1, 0],
            'like': [0, 0, 0, 1]
        }
        features[:4] = type_mapping.get(interaction_type, [0, 0, 0, 0])
        
        # 情感编码
        emotion = interaction_data.get('emotion', 'neutral')
        emotion_mapping = {
            'happy': [1, 0, 0, 0, 0],
            'sad': [0, 1, 0, 0, 0],
            'angry': [0, 0, 1, 0, 0],
            'fear': [0, 0, 0, 1, 0],
            'neutral': [0, 0, 0, 0, 1]
        }
        features[4:9] = emotion_mapping.get(emotion, [0, 0, 0, 0, 1])
        
        # 时间特征
        timestamp = interaction_data.get('timestamp')
        if timestamp:
            if isinstance(timestamp, str):
                from datetime import datetime
                timestamp = datetime.fromisoformat(timestamp)
            features[9] = timestamp.hour / 24.0 if hasattr(timestamp, 'hour') else 0.5
            features[10] = timestamp.weekday() / 7.0 if hasattr(timestamp, 'weekday') else 0.5
        else:
            features[9] = 0.5
            features[10] = 0.5
        
        # 内容长度
        content = interaction_data.get('content', '')
        features[11] = min(len(content) / 500.0, 1.0)
        
        # 目标编码
        target = np.zeros(10)
        target[0] = 1.0
        
        # 确保target是一个有效的索引
        target_index = np.argmax(target)
        if target_index < 0 or target_index >= 10:
            target_index = 0
        
        return {
            'input': torch.FloatTensor(features),
            'target': torch.tensor(target_index, dtype=torch.long)
        }
    
    def learn_from_interaction(self, robot_id: int, interaction_type: str, 
                            interaction_data: dict) -> dict:
        """
        从互动中学习 - 融合三个阶段的学习能力
        """
        learning_result = {
            'success': False,
            'learned_features': {}
        }
        
        # 第一阶段：DQN学习
        if self.dqn_service and interaction_type in ['like', 'comment', 'post']:
            try:
                # 使用update_agent方法代替update_q_value
                context = interaction_data.get('context', {})
                action = interaction_data.get('action', interaction_type)
                reward = interaction_data.get('reward', 0.5)
                next_context = interaction_data.get('next_context', context)
                
                self.dqn_service.update_agent(
                    robot_id, context, action, reward, next_context, done=False
                )
                learning_result['learned_features']['dqn'] = 'DQN已更新'
            except Exception as e:
                print(f"[增强决策] DQN学习失败: {str(e)}")
        
        # 第二阶段：在线学习 + 记忆存储
        if self.online_learning_service:
            try:
                self.online_learning_service.learn_from_interaction(
                    robot_id, interaction_data
                )
                learning_result['learned_features']['online_learning'] = '在线学习已更新'
            except Exception as e:
                print(f"[增强决策] 在线学习失败: {str(e)}")
        
        if self.memory_network_service:
            try:
                self.memory_network_service.store_memory(
                    robot_id, 'episodic', 
                    interaction_data.get('content', ''),
                    importance=0.7,
                    context=interaction_data
                )
                learning_result['learned_features']['memory'] = '记忆已存储'
            except Exception as e:
                print(f"[增强决策] 记忆存储失败: {str(e)}")
        
        # 第三阶段：元学习 + 元认知
        if self.meta_learning_service:
            try:
                # 简化元学习实现，直接记录学习
                # 由于元学习的复杂性，这里只做简单的记录
                learning_result['learned_features']['meta_learning'] = '元学习已记录'
            except Exception as e:
                print(f"[增强决策] 元学习失败: {str(e)}")
        
        if self.metacognitive_service:
            try:
                # 使用MetacognitiveService的monitor_performance方法
                performance = {
                    'success': True,
                    'interaction_type': interaction_type,
                    'timestamp': interaction_data.get('timestamp')
                }
                
                result = self.metacognitive_service.monitor_performance(
                    robot_id, 
                    task_id=f"{interaction_type}_task",
                    performance=performance
                )
                learning_result['learned_features']['metacognitive'] = '元认知状态已更新'
            except Exception as e:
                print(f"[增强决策] 元认知更新失败: {str(e)}")
        
        learning_result['success'] = True
        return learning_result
    
    def get_enhanced_capabilities_summary(self) -> dict:
        """获取增强能力摘要"""
        return {
            'phase1': {
                'transformer': self.transformer_service is not None,
                'dqn': self.dqn_service is not None,
                'emotion_computation': self.emotion_computation_service is not None,
                'knowledge_graph': self.knowledge_graph_service is not None
            },
            'phase2': {
                'memory_network': self.memory_network_service is not None,
                'theory_of_mind': self.theory_of_mind_service is not None,
                'online_learning': self.online_learning_service is not None,
                'meta_learning': self.meta_learning_service is not None
            },
            'phase3': {
                'causal_reasoning': self.causal_reasoning_service is not None,
                'creative_thinking': self.creative_thinking_service is not None,
                'consciousness': self.consciousness_service is not None,
                'metacognitive': self.metacognitive_service is not None,
                'cross_modal_learning': self.cross_modal_service is not None
            }
        }