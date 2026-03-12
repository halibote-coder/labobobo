"""
高级AI能力集成服务
将Transformer、DQN、情感计算、知识图谱等新模块集成到现有系统
"""

import json
from datetime import datetime
from typing import Dict, List, Any, Optional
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
    EMOTION_AVAILABLE = True
except ImportError:
    EMOTION_AVAILABLE = False

try:
    from modules.shared.robot_users.robot_knowledge_graph_service import KnowledgeGraphService
    KNOWLEDGE_GRAPH_AVAILABLE = True
except ImportError:
    KNOWLEDGE_GRAPH_AVAILABLE = False


class AdvancedAIIntegrationService:
    """高级AI能力集成服务类"""
    
    def __init__(self):
        self.db = BaseMySql()
        
        # 初始化各个服务
        self.transformer_service = None
        self.dqn_service = None
        self.emotion_service = None
        self.knowledge_graph_service = None
        
        self._initialize_services()
    
    def _initialize_services(self):
        """初始化所有服务"""
        if TRANSFORMER_AVAILABLE:
            try:
                self.transformer_service = TransformerService()
                print("[集成服务] Transformer服务初始化成功")
            except Exception as e:
                print(f"[集成服务] Transformer服务初始化失败: {str(e)}")
        
        if DQN_AVAILABLE:
            try:
                self.dqn_service = DQNService()
                print("[集成服务] DQN服务初始化成功")
            except Exception as e:
                print(f"[集成服务] DQN服务初始化失败: {str(e)}")
        
        if EMOTION_AVAILABLE:
            try:
                self.emotion_service = EmotionComputationService()
                print("[集成服务] 情感计算服务初始化成功")
            except Exception as e:
                print(f"[集成服务] 情感计算服务初始化失败: {str(e)}")
        
        if KNOWLEDGE_GRAPH_AVAILABLE:
            try:
                self.knowledge_graph_service = KnowledgeGraphService()
                print("[集成服务] 知识图谱服务初始化成功")
            except Exception as e:
                print(f"[集成服务] 知识图谱服务初始化失败: {str(e)}")
    
    def get_service_status(self) -> Dict[str, Any]:
        """获取所有服务状态"""
        return {
            'transformer': {
                'available': TRANSFORMER_AVAILABLE,
                'initialized': self.transformer_service is not None,
                'info': self.transformer_service.get_model_info() if self.transformer_service else {}
            },
            'dqn': {
                'available': DQN_AVAILABLE,
                'initialized': self.dqn_service is not None
            },
            'emotion': {
                'available': EMOTION_AVAILABLE,
                'initialized': self.emotion_service is not None
            },
            'knowledge_graph': {
                'available': KNOWLEDGE_GRAPH_AVAILABLE,
                'initialized': self.knowledge_graph_service is not None
            }
        }
    
    def enhanced_content_generation(self, robot_id: int, context: str, 
                                   content_type: str = 'post') -> Dict[str, Any]:
        """增强的内容生成（集成多个AI能力）"""
        # 获取机器人配置
        robot_config = self.db.select_one(
            'robot_users_config',
            where='robot_id = %s',
            where_params=(robot_id,)
        )
        
        if not robot_config:
            return {'error': '机器人不存在'}
        
        # 1. 使用Transformer检索相关记忆
        relevant_memories = []
        if self.transformer_service:
            relevant_memories = self.transformer_service.retrieve_relevant_memories(
                robot_id, context, limit=5
            )
        
        # 2. 使用情感计算分析上下文情感
        emotion_analysis = {}
        if self.emotion_service:
            emotion_analysis = self.emotion_service.analyze_emotion(context)
        
        # 3. 使用知识图谱推理
        knowledge_inferences = []
        if self.knowledge_graph_service:
            entities = self._extract_entities_from_context(context)
            for entity in entities:
                inferences = self.knowledge_graph_service.infer_knowledge(
                    robot_id, entity
                )
                knowledge_inferences.extend(inferences)
        
        # 4. 使用DQN做出决策
        dqn_decision = {}
        if self.dqn_service:
            dqn_context = self._build_dqn_context(
                robot_config, emotion_analysis, relevant_memories
            )
            dqn_decision = self.dqn_service.make_decision(robot_id, dqn_context)
        
        # 5. 生成增强的system message
        enhanced_system_message = self._generate_enhanced_system_message(
            robot_config, context, relevant_memories, 
            emotion_analysis, knowledge_inferences
        )
        
        return {
            'system_message': enhanced_system_message,
            'relevant_memories': relevant_memories,
            'emotion_analysis': emotion_analysis,
            'knowledge_inferences': knowledge_inferences,
            'dqn_decision': dqn_decision,
            'content_type': content_type
        }
    
    def _extract_entities_from_context(self, context: str) -> List[str]:
        """从上下文中提取实体"""
        entities = []
        
        # 简化的实体提取
        if self.transformer_service:
            entity_results = self.transformer_service.extract_entities(context)
            entities = [e['text'] for e in entity_results]
        else:
            # 降级方案：关键词提取
            keywords = ['我', '你', '朋友', '工作', '生活', '学习', '旅行']
            entities = [kw for kw in keywords if kw in context]
        
        return entities
    
    def _build_dqn_context(self, robot_config: Dict[str, Any], 
                           emotion_analysis: Dict[str, Any],
                           relevant_memories: List[Dict[str, Any]]) -> Dict[str, Any]:
        """构建DQN上下文"""
        return {
            'emotional_state': robot_config.get('emotional_state', 'neutral'),
            'today_interactions': 0,
            'target_affinity': 50,
            'energy_level': 0.7,
            'proficiency': 0.6,
            'social_frequency': 0.5,
            'emotion_intensity': emotion_analysis.get('intensity', 0.5),
            'memory_relevance': len(relevant_memories) / 5.0
        }
    
    def _generate_enhanced_system_message(self, robot_config: Dict[str, Any],
                                        context: str,
                                        relevant_memories: List[Dict[str, Any]],
                                        emotion_analysis: Dict[str, Any],
                                        knowledge_inferences: List[Dict[str, Any]]) -> str:
        """生成增强的system message"""
        robot_name = robot_config.get('robot_name', '机器人')
        personality = robot_config.get('personality', 'friendly')
        emotional_state = robot_config.get('emotional_state', 'neutral')
        
        # 构建记忆上下文
        memory_context = ""
        if relevant_memories:
            memory_context = "\n\n相关记忆：\n"
            for memory in relevant_memories[:3]:
                relevance = memory.get('relevance_score', 0)
                memory_context += f"- {memory['content']} (相关性: {relevance:.2f})\n"
        
        # 构建情感上下文
        emotion_context = ""
        if emotion_analysis:
            emotion = emotion_analysis.get('emotion', 'neutral')
            intensity = emotion_analysis.get('intensity', 0.5)
            emotion_context = f"\n\n情感分析：{emotion} (强度: {intensity:.2f})"
        
        # 构建知识上下文
        knowledge_context = ""
        if knowledge_inferences:
            knowledge_context = "\n\n知识推理：\n"
            for inference in knowledge_inferences[:3]:
                knowledge_context += f"- {inference}\n"
        
        # 构建增强的system message
        enhanced_message = f"""你是{robot_name}，一个集成了多种AI高级能力的智能机器人。

你的基本信息：
- 性格：{personality}
- 当前情绪：{emotional_state}
{emotion_context}{memory_context}{knowledge_context}

基于你的高级AI能力：
1. 使用Transformer深度理解上下文语义
2. 利用情感计算模型精准把握情感
3. 通过知识图谱进行推理和关联
4. 使用强化学习优化决策策略

请根据以上信息，自然地表达自己。要像真人一样真实自然，体现出你的深度理解和智能。"""
        
        return enhanced_message
    
    def enhanced_interaction_decision(self, robot_id: int, target_user_id: int,
                                  content: str) -> Dict[str, Any]:
        """增强的互动决策"""
        # 1. 情感传染分析
        contagion_result = {}
        if self.emotion_service:
            contagion_result = self.emotion_service.simulate_emotional_contagion(
                robot_id, target_user_id
            )
        
        # 2. 知识图谱关系分析
        relationship_explanation = {}
        if self.knowledge_graph_service:
            robot_entity = f"robot_{robot_id}"
            user_entity = f"user_{target_user_id}"
            relationship_explanation = self.knowledge_graph_service.explain_relation(
                robot_id, robot_entity, user_entity
            )
        
        # 3. DQN决策
        dqn_decision = {}
        if self.dqn_service:
            context = {
                'emotional_state': contagion_result.get('robot_new_emotion', 'neutral'),
                'today_interactions': 0,
                'target_affinity': contagion_result.get('intimacy', 0.5) * 100,
                'energy_level': 0.7,
                'proficiency': 0.6,
                'social_frequency': 0.5
            }
            dqn_decision = self.dqn_service.make_decision(robot_id, context)
        
        # 4. Transformer情感分析
        sentiment_analysis = {}
        if self.transformer_service:
            sentiment_analysis = self.transformer_service.analyze_sentiment(content)
        
        return {
            'contagion_result': contagion_result,
            'relationship_explanation': relationship_explanation,
            'dqn_decision': dqn_decision,
            'sentiment_analysis': sentiment_analysis,
            'recommended_action': dqn_decision.get('action', 'comment'),
            'confidence': dqn_decision.get('confidence', 0.5)
        }
    
    def enhanced_emotion_update(self, robot_id: int, stimulus: str) -> Dict[str, Any]:
        """增强的情感更新"""
        # 1. 使用情感计算模型更新情感
        emotion_update = {}
        if self.emotion_service:
            emotion_update = self.emotion_service.update_robot_emotion(
                robot_id, stimulus
            )
        
        # 2. 使用Transformer分析情感
        sentiment_analysis = {}
        if self.transformer_service:
            sentiment_analysis = self.transformer_service.analyze_sentiment(stimulus)
        
        # 3. 添加到知识图谱
        knowledge_result = {}
        if self.knowledge_graph_service:
            knowledge_result = self.knowledge_graph_service.add_knowledge(
                robot_id, stimulus, 'emotion_update'
            )
        
        # 4. 更新DQN智能体
        if self.dqn_service:
            context = {'emotional_state': emotion_update.get('new_emotion', 'neutral')}
            self.dqn_service.update_agent(robot_id, context, 'emotion_update', 
                                       0.1, context)
        
        return {
            'emotion_update': emotion_update,
            'sentiment_analysis': sentiment_analysis,
            'knowledge_result': knowledge_result
        }
    
    def enhanced_learning(self, robot_id: int, learning_type: str,
                         content: str, result: Dict[str, Any]) -> Dict[str, Any]:
        """增强的学习过程"""
        # 1. 添加到知识图谱
        knowledge_result = {}
        if self.knowledge_graph_service:
            knowledge_result = self.knowledge_graph_service.add_knowledge(
                robot_id, content, learning_type
            )
        
        # 2. 更新DQN智能体
        dqn_update = {}
        if self.dqn_service:
            context = {'emotional_state': 'neutral', 'today_interactions': 0}
            reward = self.dqn_service.calculate_reward(robot_id, learning_type, result)
            self.dqn_service.update_agent(robot_id, context, learning_type, 
                                       reward, context)
            dqn_update = {'reward': reward}
        
        # 3. 分析情感
        emotion_analysis = {}
        if self.emotion_service:
            emotion_analysis = self.emotion_service.analyze_emotion(content)
        
        # 4. 使用Transformer编码内容
        content_embedding = {}
        if self.transformer_service:
            embedding = self.transformer_service.encode_text(content)
            content_embedding = {'embedding_dim': len(embedding)}
        
        return {
            'knowledge_result': knowledge_result,
            'dqn_update': dqn_update,
            'emotion_analysis': emotion_analysis,
            'content_embedding': content_embedding
        }
    
    def get_comprehensive_analysis(self, robot_id: int) -> Dict[str, Any]:
        """获取综合分析报告"""
        analysis = {
            'service_status': self.get_service_status(),
            'timestamp': datetime.now().isoformat()
        }
        
        # 情感历史分析
        if self.emotion_service:
            analysis['emotion_history'] = self.emotion_service.get_emotion_history_analysis(
                robot_id, days=7
            )
        
        # 知识图谱统计
        if self.knowledge_graph_service:
            analysis['knowledge_graph_stats'] = self.knowledge_graph_service.get_graph_statistics(
                robot_id
            )
        
        # DQN训练统计
        if self.dqn_service:
            analysis['dqn_training_stats'] = self.dqn_service.get_training_stats(robot_id)
        
        # Transformer模型信息
        if self.transformer_service:
            analysis['transformer_info'] = self.transformer_service.get_model_info()
        
        return analysis
    
    def train_dqn_agent(self, robot_id: int, episodes: int = 10) -> Dict[str, Any]:
        """训练DQN智能体"""
        if not self.dqn_service:
            return {'error': 'DQN服务不可用'}
        
        results = []
        for episode in range(episodes):
            episode_result = self.dqn_service.train_episode(robot_id)
            results.append(episode_result)
        
        # 计算平均奖励
        avg_reward = sum(r['total_reward'] for r in results) / len(results)
        
        return {
            'episodes': episodes,
            'results': results,
            'average_reward': avg_reward,
            'final_epsilon': results[-1]['epsilon'] if results else 0.0
        }
    
    def evaluate_dqn_policy(self, robot_id: int, num_episodes: int = 10) -> Dict[str, Any]:
        """评估DQN策略"""
        if not self.dqn_service:
            return {'error': 'DQN服务不可用'}
        
        return self.dqn_service.evaluate_policy(robot_id, num_episodes)
    
    def save_all_models(self, robot_id: int, base_path: str):
        """保存所有模型"""
        results = {}
        
        if self.dqn_service:
            try:
                dqn_path = f"{base_path}/dqn_agent_{robot_id}.pt"
                self.dqn_service.save_agent_model(robot_id, dqn_path)
                results['dqn'] = {'success': True, 'path': dqn_path}
            except Exception as e:
                results['dqn'] = {'success': False, 'error': str(e)}
        
        if self.knowledge_graph_service:
            try:
                kg_path = f"{base_path}/knowledge_graph_{robot_id}.json"
                self.knowledge_graph_service.save_graph(robot_id, kg_path)
                results['knowledge_graph'] = {'success': True, 'path': kg_path}
            except Exception as e:
                results['knowledge_graph'] = {'success': False, 'error': str(e)}
        
        return results
    
    def load_all_models(self, robot_id: int, base_path: str):
        """加载所有模型"""
        results = {}
        
        if self.dqn_service:
            try:
                dqn_path = f"{base_path}/dqn_agent_{robot_id}.pt"
                self.dqn_service.load_agent_model(robot_id, dqn_path)
                results['dqn'] = {'success': True, 'path': dqn_path}
            except Exception as e:
                results['dqn'] = {'success': False, 'error': str(e)}
        
        if self.knowledge_graph_service:
            try:
                kg_path = f"{base_path}/knowledge_graph_{robot_id}.json"
                self.knowledge_graph_service.load_graph(robot_id, kg_path)
                results['knowledge_graph'] = {'success': True, 'path': kg_path}
            except Exception as e:
                results['knowledge_graph'] = {'success': False, 'error': str(e)}
        
        return results