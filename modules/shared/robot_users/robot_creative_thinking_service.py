"""
创造性思维模块（生成式AI）服务
实现创意生成、发散思维、组合创新、类比推理
"""

import numpy as np
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from collections import defaultdict
import random
from config.database import BaseMySql

try:
    import torch
    import torch.nn as nn
    import torch.nn.functional as F
    PYTORCH_AVAILABLE = True
except ImportError:
    PYTORCH_AVAILABLE = False
    print("[警告] PyTorch未安装，创造性思维功能将使用简化版本")


class ConceptSpace:
    """概念空间"""
    
    def __init__(self, space_id: str = 'default'):
        self.space_id = space_id
        self.concepts = {}
        self.concept_embeddings = {}
        self.concept_relations = defaultdict(list)
        
        # 创新历史
        self.innovation_history = []
    
    def add_concept(self, concept_id: str, concept_name: str,
                   embedding: Optional[np.ndarray] = None,
                   attributes: Optional[Dict[str, Any]] = None):
        """添加概念"""
        if embedding is None:
            embedding = np.random.randn(128)
        
        self.concepts[concept_id] = {
            'id': concept_id,
            'name': concept_name,
            'attributes': attributes or {},
            'embedding': embedding,
            'creativity_score': 0.0,
            'usage_count': 0
        }
        
        self.concept_embeddings[concept_id] = embedding
    
    def add_relation(self, concept1: str, concept2: str, relation_type: str = 'related'):
        """添加概念关系"""
        self.concept_relations[concept1].append({
            'target': concept2,
            'relation_type': relation_type
        })
    
    def get_similar_concepts(self, concept_id: str, top_k: int = 5) -> List[Tuple[str, float]]:
        """获取相似概念"""
        if concept_id not in self.concept_embeddings:
            return []
        
        embedding = self.concept_embeddings[concept_id]
        similarities = []
        
        for other_id, other_embedding in self.concept_embeddings.items():
            if other_id != concept_id:
                similarity = self._compute_cosine_similarity(embedding, other_embedding)
                similarities.append((other_id, similarity))
        
        similarities.sort(key=lambda x: x[1], reverse=True)
        return similarities[:top_k]
    
    def _compute_cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """计算余弦相似度"""
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)
    
    def combine_concepts(self, concept_ids: List[str],
                        combination_method: str = 'average') -> np.ndarray:
        """组合概念"""
        embeddings = [self.concept_embeddings[cid] for cid in concept_ids 
                     if cid in self.concept_embeddings]
        
        if not embeddings:
            return np.random.randn(128)
        
        if combination_method == 'average':
            combined = np.mean(embeddings, axis=0)
        elif combination_method == 'weighted':
            weights = np.random.rand(len(embeddings))
            weights = weights / np.sum(weights)
            combined = np.average(embeddings, axis=0, weights=weights)
        else:
            combined = np.mean(embeddings, axis=0)
        
        return combined


class DivergentThinking:
    """发散思维"""
    
    def __init__(self, concept_space: ConceptSpace):
        self.concept_space = concept_space
        self.divergence_strategies = {
            'random': self._random_divergence,
            'semantic': self._semantic_divergence,
            'associative': self._associative_divergence,
            'analogical': self._analogical_divergence
        }
    
    def generate_ideas(self, seed_concept: str, num_ideas: int = 10,
                        strategy: str = 'semantic') -> List[Dict[str, Any]]:
        """生成创意"""
        if strategy not in self.divergence_strategies:
            strategy = 'semantic'
        
        divergence_func = self.divergence_strategies[strategy]
        ideas = divergence_func(seed_concept, num_ideas)
        
        # 计算创意分数
        for idea in ideas:
            idea['creativity_score'] = self._calculate_creativity_score(idea)
        
        return ideas
    
    def _random_divergence(self, seed_concept: str, num_ideas: int) -> List[Dict[str, Any]]:
        """随机发散"""
        ideas = []
        
        for i in range(num_ideas):
            # 随机选择概念
            all_concepts = list(self.concept_space.concepts.keys())
            if all_concepts:
                random_concept = random.choice(all_concepts)
                
                # 组合概念
                combined_embedding = self.concept_space.combine_concepts(
                    [seed_concept, random_concept], 'average'
                )
                
                ideas.append({
                    'id': f'idea_{i}',
                    'seed_concept': seed_concept,
                    'combined_concept': random_concept,
                    'embedding': combined_embedding,
                    'generation_method': 'random_divergence',
                    'novelty': random.random()
                })
        
        return ideas
    
    def _semantic_divergence(self, seed_concept: str, num_ideas: int) -> List[Dict[str, Any]]:
        """语义发散"""
        ideas = []
        
        # 获取相似概念
        similar_concepts = self.concept_space.get_similar_concepts(seed_concept, top_k=num_ideas * 2)
        
        for i, (concept_id, similarity) in enumerate(similar_concepts[:num_ideas]):
            # 组合概念
            combined_embedding = self.concept_space.combine_concepts(
                [seed_concept, concept_id], 'weighted'
            )
            
            ideas.append({
                'id': f'idea_{i}',
                'seed_concept': seed_concept,
                'related_concept': concept_id,
                'similarity': similarity,
                'embedding': combined_embedding,
                'generation_method': 'semantic_divergence',
                'novelty': 1.0 - similarity
            })
        
        return ideas
    
    def _associative_divergence(self, seed_concept: str, num_ideas: int) -> List[Dict[str, Any]]:
        """联想发散"""
        ideas = []
        
        # 获取关联概念
        if seed_concept in self.concept_space.concept_relations:
            relations = self.concept_space.concept_relations[seed_concept]
            
            for i, relation in enumerate(relations[:num_ideas]):
                target_concept = relation['target']
                
                # 组合概念
                combined_embedding = self.concept_space.combine_concepts(
                    [seed_concept, target_concept], 'average'
                )
                
                ideas.append({
                    'id': f'idea_{i}',
                    'seed_concept': seed_concept,
                    'associated_concept': target_concept,
                    'relation_type': relation['relation_type'],
                    'embedding': combined_embedding,
                    'generation_method': 'associative_divergence',
                    'novelty': random.random()
                })
        
        # 如果没有足够的关联，使用随机发散
        if len(ideas) < num_ideas:
            random_ideas = self._random_divergence(seed_concept, num_ideas - len(ideas))
            ideas.extend(random_ideas)
        
        return ideas
    
    def _analogical_divergence(self, seed_concept: str, num_ideas: int) -> List[Dict[str, Any]]:
        """类比发散"""
        ideas = []
        
        # 获取相似概念作为类比源
        similar_concepts = self.concept_space.get_similar_concepts(seed_concept, top_k=5)
        
        for i in range(num_ideas):
            if similar_concepts:
                # 选择类比源
                source_concept, _ = random.choice(similar_concepts)
                
                # 获取源概念的关联
                if source_concept in self.concept_space.concept_relations:
                    relations = self.concept_space.concept_relations[source_concept]
                    if relations:
                        target_concept = random.choice(relations)['target']
                        
                        # 创建类比
                        combined_embedding = self.concept_space.combine_concepts(
                            [seed_concept, target_concept], 'weighted'
                        )
                        
                        ideas.append({
                            'id': f'idea_{i}',
                            'seed_concept': seed_concept,
                            'analogy_source': source_concept,
                            'analogy_target': target_concept,
                            'embedding': combined_embedding,
                            'generation_method': 'analogical_divergence',
                            'novelty': random.random()
                        })
            
            # 如果类比失败，使用语义发散
            if len(ideas) <= i:
                semantic_ideas = self._semantic_divergence(seed_concept, 1)
                if semantic_ideas:
                    ideas.append(semantic_ideas[0])
        
        return ideas
    
    def _calculate_creativity_score(self, idea: Dict[str, Any]) -> float:
        """计算创意分数"""
        factors = []
        
        # 新颖性
        novelty = idea.get('novelty', 0.5)
        factors.append(novelty)
        
        # 复杂性（基于嵌入的方差）
        embedding = idea.get('embedding', np.random.randn(128))
        complexity = np.std(embedding)
        factors.append(min(complexity, 1.0))
        
        # 多样性（基于生成方法）
        method = idea.get('generation_method', 'random')
        method_scores = {
            'random_divergence': 0.3,
            'semantic_divergence': 0.5,
            'associative_divergence': 0.7,
            'analogical_divergence': 0.9
        }
        factors.append(method_scores.get(method, 0.5))
        
        return np.mean(factors)


class ConvergentThinking:
    """收敛思维"""
    
    def __init__(self, concept_space: ConceptSpace):
        self.concept_space = concept_space
    
    def evaluate_ideas(self, ideas: List[Dict[str, Any]],
                       criteria: Optional[Dict[str, float]] = None) -> List[Dict[str, Any]]:
        """评估创意"""
        if criteria is None:
            criteria = {
                'creativity': 0.4,
                'feasibility': 0.3,
                'novelty': 0.2,
                'utility': 0.1
            }
        
        for idea in ideas:
            # 计算总分
            creativity = idea.get('creativity_score', 0.5)
            novelty = idea.get('novelty', 0.5)
            feasibility = random.random()  # 简化
            utility = random.random()  # 简化
            
            idea['evaluation'] = {
                'creativity': creativity,
                'feasibility': feasibility,
                'novelty': novelty,
                'utility': utility,
                'total_score': (
                    creativity * criteria['creativity'] +
                    feasibility * criteria['feasibility'] +
                    novelty * criteria['novelty'] +
                    utility * criteria['utility']
                )
            }
        
        # 按总分排序
        ideas.sort(key=lambda x: x['evaluation']['total_score'], reverse=True)
        
        return ideas
    
    def select_best_ideas(self, ideas: List[Dict[str, Any]],
                          top_k: int = 3) -> List[Dict[str, Any]]:
        """选择最佳创意"""
        evaluated_ideas = self.evaluate_ideas(ideas)
        return evaluated_ideas[:top_k]


class CreativeThinkingService:
    """创造性思维服务类"""
    
    def __init__(self):
        self.db = BaseMySql()
        self.concept_spaces = {}
        self.divergent_thinkers = {}
        self.convergent_thinkers = {}
        
        # 创造性思维策略
        self.creative_strategies = {
            'brainstorming': self._brainstorming_strategy,
            'scamper': self._scamper_strategy,
            'morphological_analysis': self._morphological_analysis_strategy,
            'lateral_thinking': self._lateral_thinking_strategy
        }
        
        # 初始化基础概念空间
        self._initialize_base_concepts()
    
    def _initialize_base_concepts(self):
        """初始化基础概念"""
        base_concepts = [
            ('happiness', '快乐'),
            ('friendship', '友谊'),
            ('creativity', '创造力'),
            ('innovation', '创新'),
            ('communication', '交流'),
            ('collaboration', '合作'),
            ('learning', '学习'),
            ('growth', '成长'),
            ('adventure', '冒险'),
            ('discovery', '发现')
        ]
        
        for concept_id, concept_name in base_concepts:
            self._add_base_concept(concept_id, concept_name)
    
    def _add_base_concept(self, concept_id: str, concept_name: str):
        """添加基础概念"""
        space = self.get_concept_space('base')
        space.add_concept(concept_id, concept_name)
    
    def get_concept_space(self, space_id: str = 'default') -> ConceptSpace:
        """获取或创建概念空间"""
        if space_id not in self.concept_spaces:
            self.concept_spaces[space_id] = ConceptSpace(space_id)
            
            # 创建发散和收敛思维器
            self.divergent_thinkers[space_id] = DivergentThinking(self.concept_spaces[space_id])
            self.convergent_thinkers[space_id] = ConvergentThinking(self.concept_spaces[space_id])
        
        return self.concept_spaces[space_id]
    
    def get_divergent_thinking(self, robot_id: int) -> DivergentThinking:
        """获取或创建发散思维器"""
        space_id = f'robot_{robot_id}'
        if space_id not in self.divergent_thinkers:
            self.get_concept_space(space_id)
        return self.divergent_thinkers[space_id]
    
    def get_convergent_thinking(self, robot_id: int) -> ConvergentThinking:
        """获取或创建收敛思维器"""
        space_id = f'robot_{robot_id}'
        if space_id not in self.convergent_thinkers:
            self.get_concept_space(space_id)
        return self.convergent_thinkers[space_id]
    
    def generate_creative_content(self, robot_id: int, prompt: str,
                                 strategy: str = 'brainstorming',
                                 num_ideas: int = 10) -> Dict[str, Any]:
        """生成创意内容"""
        space = self.get_concept_space(f'robot_{robot_id}')
        
        # 添加提示作为概念
        prompt_id = f'prompt_{datetime.now().strftime("%Y%m%d_%H%M%S")}'
        space.add_concept(prompt_id, prompt)
        
        # 使用策略生成创意
        if strategy in self.creative_strategies:
            strategy_func = self.creative_strategies[strategy]
            ideas = strategy_func(space, prompt_id, num_ideas)
        else:
            # 默认使用头脑风暴
            ideas = self._brainstorming_strategy(space, prompt_id, num_ideas)
        
        # 评估和选择最佳创意
        convergent = self.convergent_thinkers[f'robot_{robot_id}']
        best_ideas = convergent.select_best_ideas(ideas, top_k=3)
        
        return {
            'prompt': prompt,
            'strategy': strategy,
            'total_ideas': len(ideas),
            'best_ideas': best_ideas,
            'creativity_metrics': self._compute_creativity_metrics(ideas)
        }
    
    def _brainstorming_strategy(self, space: ConceptSpace, seed_concept: str,
                                num_ideas: int) -> List[Dict[str, Any]]:
        """头脑风暴策略"""
        divergent = DivergentThinking(space)
        
        # 混合多种发散方法
        ideas = []
        methods = ['semantic', 'associative', 'analogical']
        
        for method in methods:
            method_ideas = divergent.generate_ideas(
                seed_concept, num_ideas // len(methods), method
            )
            ideas.extend(method_ideas)
        
        return ideas
    
    def _scamper_strategy(self, space: ConceptSpace, seed_concept: str,
                           num_ideas: int) -> List[Dict[str, Any]]:
        """SCAMPER策略（替代、组合、调整、修改、其他用途、消除、重新排列）"""
        scamper_methods = ['substitute', 'combine', 'adapt', 'modify', 
                          'put_to_other_use', 'eliminate', 'reverse']
        ideas = []
        
        for i, method in enumerate(scamper_methods[:num_ideas]):
            similar_concepts = space.get_similar_concepts(seed_concept, top_k=3)
            
            if similar_concepts:
                concept_id, similarity = similar_concepts[0]
                combined_embedding = space.combine_concepts(
                    [seed_concept, concept_id], 'weighted'
                )
                
                ideas.append({
                    'id': f'scamper_{i}',
                    'seed_concept': seed_concept,
                    'scamper_method': method,
                    'related_concept': concept_id,
                    'embedding': combined_embedding,
                    'generation_method': 'scamper',
                    'novelty': 1.0 - similarity
                })
        
        return ideas
    
    def _morphological_analysis_strategy(self, space: ConceptSpace, seed_concept: str,
                                       num_ideas: int) -> List[Dict[str, Any]]:
        """形态分析策略"""
        # 简化版本：组合多个概念
        all_concepts = list(space.concepts.keys())
        ideas = []
        
        for i in range(num_ideas):
            # 随机选择3个概念组合
            if len(all_concepts) >= 3:
                selected = random.sample(all_concepts, 3)
                if seed_concept not in selected:
                    selected[0] = seed_concept
                
                combined_embedding = space.combine_concepts(selected, 'weighted')
                
                ideas.append({
                    'id': f'morphological_{i}',
                    'seed_concept': seed_concept,
                    'combined_concepts': selected,
                    'embedding': combined_embedding,
                    'generation_method': 'morphological_analysis',
                    'novelty': random.random()
                })
        
        return ideas
    
    def _lateral_thinking_strategy(self, space: ConceptSpace, seed_concept: str,
                                    num_ideas: int) -> List[Dict[str, Any]]:
        """横向思维策略"""
        ideas = []
        
        # 使用随机发散打破常规思维
        divergent = DivergentThinking(space)
        random_ideas = divergent.generate_ideas(seed_concept, num_ideas, 'random')
        
        # 添加一些"跳出框框"的想法
        for i, idea in enumerate(random_ideas):
            idea['generation_method'] = 'lateral_thinking'
            idea['lateral_score'] = random.random()
            ideas.append(idea)
        
        return ideas
    
    def _compute_creativity_metrics(self, ideas: List[Dict[str, Any]]) -> Dict[str, float]:
        """计算创意指标"""
        if not ideas:
            return {}
        
        creativity_scores = [idea.get('creativity_score', 0.5) for idea in ideas]
        novelty_scores = [idea.get('novelty', 0.5) for idea in ideas]
        
        return {
            'avg_creativity': np.mean(creativity_scores),
            'max_creativity': np.max(creativity_scores),
            'avg_novelty': np.mean(novelty_scores),
            'max_novelty': np.max(novelty_scores),
            'diversity': np.std(creativity_scores),
            'total_ideas': len(ideas)
        }
    
    def perform_analogical_reasoning(self, robot_id: int, source: str,
                                     target: str) -> Dict[str, Any]:
        """执行类比推理"""
        space = self.get_concept_space(f'robot_{robot_id}')
        
        # 获取源概念的相似概念
        source_similar = space.get_similar_concepts(source, top_k=5)
        
        # 获取目标概念的相似概念
        target_similar = space.get_similar_concepts(target, top_k=5)
        
        # 找到共同概念作为类比桥梁
        source_ids = set(cid for cid, _ in source_similar)
        target_ids = set(cid for cid, _ in target_similar)
        bridge_concepts = source_ids & target_ids
        
        # 生成类比
        analogies = []
        if bridge_concepts:
            for bridge in bridge_concepts:
                analogies.append({
                    'source': source,
                    'target': target,
                    'bridge': bridge,
                    'analogy_type': 'structural',
                    'strength': random.random()
                })
        
        return {
            'source': source,
            'target': target,
            'bridge_concepts': list(bridge_concepts),
            'analogies': analogies,
            'analogy_count': len(analogies)
        }
    
    def get_creative_thinking_capabilities(self) -> Dict[str, Any]:
        """获取创造性思维能力"""
        return {
            'divergent_thinking': True,
            'convergent_thinking': True,
            'analogical_reasoning': True,
            'concept_combination': True,
            'creative_strategies': list(self.creative_strategies.keys()),
            'concept_spaces': len(self.concept_spaces),
            'total_concepts': sum(len(space.concepts) for space in self.concept_spaces.values())
        }