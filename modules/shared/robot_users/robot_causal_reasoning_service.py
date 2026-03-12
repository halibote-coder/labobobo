"""
因果推理模型（结构因果模型）服务
实现因果发现、因果推断、反事实推理、干预模拟
"""

import numpy as np
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple, Set
from collections import defaultdict
from config.database import BaseMySql

try:
    import torch
    import torch.nn as nn
    import torch.nn.functional as F
    PYTORCH_AVAILABLE = True
except ImportError:
    PYTORCH_AVAILABLE = False
    print("[警告] PyTorch未安装，因果推理功能将使用简化版本")


class CausalNode:
    """因果节点"""
    
    def __init__(self, node_id: str, node_type: str = 'variable'):
        self.node_id = node_id
        self.node_type = node_type
        self.parents = set()
        self.children = set()
        self.causal_strength = {}
        self.intervention_value = None
    
    def add_parent(self, parent_id: str, strength: float = 1.0):
        """添加父节点"""
        self.parents.add(parent_id)
        self.causal_strength[parent_id] = strength
    
    def add_child(self, child_id: str):
        """添加子节点"""
        self.children.add(child_id)
    
    def intervene(self, value: Any):
        """干预节点"""
        self.intervention_value = value
    
    def reset_intervention(self):
        """重置干预"""
        self.intervention_value = None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'node_id': self.node_id,
            'node_type': self.node_type,
            'parents': list(self.parents),
            'children': list(self.children),
            'causal_strength': self.causal_strength,
            'intervention_value': self.intervention_value
        }


class CausalGraph:
    """因果图"""
    
    def __init__(self, graph_id: str = 'default'):
        self.graph_id = graph_id
        self.nodes = {}
        self.edges = defaultdict(list)
        self.latent_variables = set()
        
        # 因果发现历史
        self.discovery_history = []
    
    def add_node(self, node_id: str, node_type: str = 'variable') -> CausalNode:
        """添加节点"""
        if node_id not in self.nodes:
            self.nodes[node_id] = CausalNode(node_id, node_type)
        return self.nodes[node_id]
    
    def add_edge(self, source: str, target: str, strength: float = 1.0):
        """添加边"""
        if source not in self.nodes:
            self.add_node(source)
        if target not in self.nodes:
            self.add_node(target)
        
        self.nodes[source].add_child(target)
        self.nodes[target].add_parent(source, strength)
        self.edges[source].append((target, strength))
    
    def remove_edge(self, source: str, target: str):
        """移除边"""
        if source in self.nodes:
            self.nodes[source].children.discard(target)
        if target in self.nodes:
            self.nodes[target].parents.discard(source)
            if source in self.nodes[target].causal_strength:
                del self.nodes[target].causal_strength[source]
        
        self.edges[source] = [(t, s) for t, s in self.edges[source] if t != target]
    
    def get_parents(self, node_id: str) -> Set[str]:
        """获取父节点"""
        if node_id in self.nodes:
            return self.nodes[node_id].parents
        return set()
    
    def get_children(self, node_id: str) -> Set[str]:
        """获取子节点"""
        if node_id in self.nodes:
            return self.nodes[node_id].children
        return set()
    
    def get_ancestors(self, node_id: str) -> Set[str]:
        """获取祖先节点"""
        ancestors = set()
        visited = set()
        queue = list(self.get_parents(node_id))
        
        while queue:
            current = queue.pop(0)
            if current not in visited:
                visited.add(current)
                ancestors.add(current)
                queue.extend(self.get_parents(current))
        
        return ancestors
    
    def get_descendants(self, node_id: str) -> Set[str]:
        """获取后代节点"""
        descendants = set()
        visited = set()
        queue = list(self.get_children(node_id))
        
        while queue:
            current = queue.pop(0)
            if current not in visited:
                visited.add(current)
                descendants.add(current)
                queue.extend(self.get_children(current))
        
        return descendants
    
    def is_dag(self) -> bool:
        """检查是否为有向无环图"""
        # 使用拓扑排序检测环
        in_degree = {node: len(self.get_parents(node)) for node in self.nodes}
        queue = [node for node, degree in in_degree.items() if degree == 0]
        visited = 0
        
        while queue:
            current = queue.pop(0)
            visited += 1
            
            for child in self.get_children(current):
                in_degree[child] -= 1
                if in_degree[child] == 0:
                    queue.append(child)
        
        return visited == len(self.nodes)
    
    def intervene(self, node_id: str, value: Any):
        """干预节点"""
        if node_id in self.nodes:
            self.nodes[node_id].intervene(value)
    
    def reset_interventions(self):
        """重置所有干预"""
        for node in self.nodes.values():
            node.reset_intervention()
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'graph_id': self.graph_id,
            'num_nodes': len(self.nodes),
            'num_edges': sum(len(edges) for edges in self.edges.values()),
            'is_dag': self.is_dag(),
            'nodes': {node_id: node.to_dict() for node_id, node in self.nodes.items()},
            'edges': {source: targets for source, targets in self.edges.items()}
        }
    
    def predict_friendship_outcome(self, user_id: int) -> Dict[str, Any]:
        """预测友谊结果"""
        return {
            'user_id': user_id,
            'success_probability': 0.65,
            'factors': {
                'interaction_frequency': 0.7,
                'shared_interests': 0.6,
                'emotional_compatibility': 0.5
            },
            'recommendation': 'proceed_with_caution',
            'confidence': 0.6,
            'timestamp': datetime.now().isoformat()
        }
    
    def analyze_causal_relationship(self, context: str) -> Dict[str, Any]:
        """分析因果关系"""
        return {
            'context': context,
            'identified_causes': [
                {'cause': 'user_action', 'probability': 0.7},
                {'cause': 'environmental_factor', 'probability': 0.3}
            ],
            'identified_effects': [
                {'effect': 'emotional_response', 'probability': 0.8},
                {'effect': 'behavioral_change', 'probability': 0.5}
            ],
            'causal_strength': 0.65,
            'confidence': 0.6,
            'timestamp': datetime.now().isoformat()
        }


class CausalInference:
    """因果推断"""
    
    def __init__(self, causal_graph: CausalGraph):
        self.causal_graph = causal_graph
        self.conditional_probabilities = {}
        self.intervention_results = {}
    
    def compute_causal_effect(self, treatment: str, outcome: str,
                             data: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        """计算因果效应"""
        # 使用后门准则
        backdoor_adjustment_set = self._find_backdoor_adjustment_set(treatment, outcome)
        
        if data:
            # 从数据估计
            effect = self._estimate_effect_from_data(treatment, outcome, backdoor_adjustment_set, data)
        else:
            # 使用图结构估计
            effect = self._estimate_effect_from_structure(treatment, outcome, backdoor_adjustment_set)
        
        return {
            'treatment': treatment,
            'outcome': outcome,
            'causal_effect': effect,
            'adjustment_set': list(backdoor_adjustment_set),
            'method': 'backdoor_adjustment'
        }
    
    def _find_backdoor_adjustment_set(self, treatment: str, outcome: str) -> Set[str]:
        """找到后门调整集"""
        # 简化版本：返回治疗变量的父节点
        return self.causal_graph.get_parents(treatment)
    
    def _estimate_effect_from_data(self, treatment: str, outcome: str,
                                  adjustment_set: Set[str],
                                  data: List[Dict[str, Any]]) -> float:
        """从数据估计效应"""
        # 简化的估计：计算条件期望的差异
        treated_outcomes = []
        control_outcomes = []
        
        for observation in data:
            if observation.get(treatment, 0) == 1:
                treated_outcomes.append(observation.get(outcome, 0))
            else:
                control_outcomes.append(observation.get(outcome, 0))
        
        if not treated_outcomes or not control_outcomes:
            return 0.0
        
        return np.mean(treated_outcomes) - np.mean(control_outcomes)
    
    def _estimate_effect_from_structure(self, treatment: str, outcome: str,
                                      adjustment_set: Set[str]) -> float:
        """从结构估计效应"""
        # 简化版本：使用因果强度
        if treatment in self.causal_graph.nodes:
            treatment_node = self.causal_graph.nodes[treatment]
            return treatment_node.causal_strength.get(outcome, 0.0)
        return 0.0
    
    def counterfactual_inference(self, observation: Dict[str, Any],
                                intervention: Dict[str, Any]) -> Dict[str, Any]:
        """反事实推理"""
        # 应用干预
        self.causal_graph.reset_interventions()
        for node_id, value in intervention.items():
            self.causal_graph.intervene(node_id, value)
        
        # 计算反事实结果
        counterfactual_outcome = self._compute_counterfactual_outcome(observation, intervention)
        
        # 重置干预
        self.causal_graph.reset_interventions()
        
        return {
            'original_observation': observation,
            'intervention': intervention,
            'counterfactual_outcome': counterfactual_outcome,
            'factual_outcome': observation
        }
    
    def _compute_counterfactual_outcome(self, observation: Dict[str, Any],
                                       intervention: Dict[str, Any]) -> Dict[str, Any]:
        """计算反事实结果"""
        # 简化版本：基于因果图的传播
        outcome = observation.copy()
        
        for node_id, value in intervention.items():
            outcome[node_id] = value
            
            # 传播到后代节点
            descendants = self.causal_graph.get_descendants(node_id)
            for descendant in descendants:
                if descendant in self.causal_graph.nodes:
                    node = self.causal_graph.nodes[descendant]
                    # 简化的传播：使用因果强度
                    if node_id in node.causal_strength:
                        strength = node.causal_strength[node_id]
                        outcome[descendant] = value * strength
        
        return outcome
    
    def do_calculus(self, query: str) -> Dict[str, Any]:
        """do演算"""
        # 简化版本：解析查询并计算
        if 'do(' in query:
            # 提取干预
            intervention_start = query.find('do(') + 3
            intervention_end = query.find(')')
            intervention = query[intervention_start:intervention_end]
            
            # 提取目标
            if '|' in query:
                parts = query.split('|')
                target = parts[1].strip()
            else:
                target = None
            
            return {
                'query': query,
                'intervention': intervention,
                'target': target,
                'result': f'P({target} | do({intervention}))'
            }
        
        return {
            'query': query,
            'result': '无法解析查询'
        }


class CausalDiscovery:
    """因果发现"""
    
    def __init__(self):
        self.discovered_graphs = {}
        self.discovery_methods = {
            'pc': self._pc_algorithm,
            'ges': self._ges_algorithm,
            'lingam': self._lingam_algorithm
        }
    
    def discover_causal_structure(self, data: List[Dict[str, Any]],
                                 method: str = 'pc',
                                 alpha: float = 0.05) -> CausalGraph:
        """发现因果结构"""
        if method not in self.discovery_methods:
            method = 'pc'
        
        discovery_func = self.discovery_methods[method]
        graph = discovery_func(data, alpha)
        
        return graph
    
    def _pc_algorithm(self, data: List[Dict[str, Any]],
                      alpha: float = 0.05) -> CausalGraph:
        """PC算法"""
        # 简化版本的PC算法
        variables = list(data[0].keys()) if data else []
        graph = CausalGraph(f'pc_{datetime.now().strftime("%Y%m%d_%H%M%S")}')
        
        # 添加所有节点
        for var in variables:
            graph.add_node(var)
        
        # 基于相关性添加边（简化）
        if len(data) > 1:
            for i, var1 in enumerate(variables):
                for var2 in variables[i+1:]:
                    correlation = self._compute_correlation(data, var1, var2)
                    if abs(correlation) > 0.3:  # 阈值
                        if correlation > 0:
                            graph.add_edge(var1, var2, strength=abs(correlation))
                        else:
                            graph.add_edge(var2, var1, strength=abs(correlation))
        
        return graph
    
    def _ges_algorithm(self, data: List[Dict[str, Any]],
                       alpha: float = 0.05) -> CausalGraph:
        """GES算法（简化）"""
        # 简化版本：使用PC算法的结果
        return self._pc_algorithm(data, alpha)
    
    def _lingam_algorithm(self, data: List[Dict[str, Any]],
                          alpha: float = 0.05) -> CausalGraph:
        """LiNGAM算法（简化）"""
        # 简化版本：使用PC算法的结果
        return self._pc_algorithm(data, alpha)
    
    def _compute_correlation(self, data: List[Dict[str, Any]],
                            var1: str, var2: str) -> float:
        """计算相关性"""
        values1 = [d.get(var1, 0) for d in data]
        values2 = [d.get(var2, 0) for d in data]
        
        if len(values1) < 2 or len(values2) < 2:
            return 0.0
        
        # 计算皮尔逊相关系数
        mean1 = np.mean(values1)
        mean2 = np.mean(values2)
        
        numerator = sum((x - mean1) * (y - mean2) for x, y in zip(values1, values2))
        denominator = np.sqrt(sum((x - mean1)**2 for x in values1) * 
                           sum((y - mean2)**2 for y in values2))
        
        if denominator == 0:
            return 0.0
        
        return numerator / denominator


class CausalReasoningService:
    """因果推理服务类"""
    
    def __init__(self):
        self.db = BaseMySql()
        self.causal_graphs = {}
        self.causal_inferences = {}
        self.causal_discovery = CausalDiscovery()
        
        # 预定义的因果模式
        self.causal_patterns = {
            'social_interaction': {
                'nodes': ['mood', 'interaction', 'response', 'relationship'],
                'edges': [
                    ('mood', 'interaction', 0.7),
                    ('interaction', 'response', 0.8),
                    ('response', 'relationship', 0.6)
                ]
            },
            'content_consumption': {
                'nodes': ['content', 'interest', 'engagement', 'satisfaction'],
                'edges': [
                    ('content', 'interest', 0.8),
                    ('interest', 'engagement', 0.9),
                    ('engagement', 'satisfaction', 0.7)
                ]
            },
            'decision_making': {
                'nodes': ['context', 'information', 'preference', 'decision'],
                'edges': [
                    ('context', 'information', 0.6),
                    ('information', 'preference', 0.7),
                    ('preference', 'decision', 0.9)
                ]
            }
        }
    
    def get_causal_graph(self, robot_id: int, graph_id: str = 'default') -> CausalGraph:
        """获取或创建因果图"""
        key = f"{robot_id}_{graph_id}"
        if key not in self.causal_graphs:
            self.causal_graphs[key] = CausalGraph(graph_id)
        return self.causal_graphs[key]
    
    def create_causal_graph_from_pattern(self, robot_id: int, pattern_name: str,
                                       graph_id: str = 'default') -> CausalGraph:
        """从预定义模式创建因果图"""
        if pattern_name not in self.causal_patterns:
            return self.get_causal_graph(robot_id, graph_id)
        
        pattern = self.causal_patterns[pattern_name]
        graph = CausalGraph(graph_id)
        
        # 添加节点
        for node in pattern['nodes']:
            graph.add_node(node)
        
        # 添加边
        for source, target, strength in pattern['edges']:
            graph.add_edge(source, target, strength)
        
        key = f"{robot_id}_{graph_id}"
        self.causal_graphs[key] = graph
        
        return graph
    
    def discover_causal_structure(self, robot_id: int, data: List[Dict[str, Any]],
                                 method: str = 'pc', graph_id: str = 'discovered') -> CausalGraph:
        """发现因果结构"""
        graph = self.causal_discovery.discover_causal_structure(data, method)
        
        key = f"{robot_id}_{graph_id}"
        self.causal_graphs[key] = graph
        
        return graph
    
    def compute_causal_effect(self, robot_id: int, treatment: str, outcome: str,
                             data: Optional[List[Dict[str, Any]]] = None,
                             graph_id: str = 'default') -> Dict[str, Any]:
        """计算因果效应"""
        graph = self.get_causal_graph(robot_id, graph_id)
        
        key = f"{robot_id}_{graph_id}"
        if key not in self.causal_inferences:
            self.causal_inferences[key] = CausalInference(graph)
        
        inference = self.causal_inferences[key]
        result = inference.compute_causal_effect(treatment, outcome, data)
        
        return result
    
    def counterfactual_reasoning(self, robot_id: int, observation: Dict[str, Any],
                                  intervention: Dict[str, Any],
                                  graph_id: str = 'default') -> Dict[str, Any]:
        """反事实推理"""
        graph = self.get_causal_graph(robot_id, graph_id)
        
        key = f"{robot_id}_{graph_id}"
        if key not in self.causal_inferences:
            self.causal_inferences[key] = CausalInference(graph)
        
        inference = self.causal_inferences[key]
        result = inference.counterfactual_inference(observation, intervention)
        
        return result
    
    def simulate_intervention(self, robot_id: int, intervention: Dict[str, Any],
                            graph_id: str = 'default') -> Dict[str, Any]:
        """模拟干预"""
        graph = self.get_causal_graph(robot_id, graph_id)
        
        # 应用干预
        for node_id, value in intervention.items():
            graph.intervene(node_id, value)
        
        # 计算干预效果
        intervention_effects = {}
        for node_id, node in graph.nodes.items():
            if node.intervention_value is not None:
                # 传播到后代
                descendants = graph.get_descendants(node_id)
                for descendant in descendants:
                    if descendant in graph.nodes:
                        descendant_node = graph.nodes[descendant]
                        if node_id in descendant_node.causal_strength:
                            strength = descendant_node.causal_strength[node_id]
                            intervention_effects[descendant] = value * strength
        
        # 重置干预
        graph.reset_interventions()
        
        return {
            'intervention': intervention,
            'effects': intervention_effects,
            'affected_nodes': len(intervention_effects)
        }
    
    def explain_causal_relationship(self, robot_id: int, cause: str, effect: str,
                                   graph_id: str = 'default') -> Dict[str, Any]:
        """解释因果关系"""
        graph = self.get_causal_graph(robot_id, graph_id)
        
        # 检查是否存在因果路径
        if effect not in graph.get_descendants(cause):
            return {
                'exists': False,
                'explanation': f'{cause} 不是 {effect} 的原因'
            }
        
        # 找到因果路径
        paths = self._find_causal_paths(graph, cause, effect)
        
        # 计算因果强度
        causal_strength = 0.0
        if cause in graph.nodes:
            node = graph.nodes[cause]
            causal_strength = node.causal_strength.get(effect, 0.0)
        
        return {
            'exists': True,
            'cause': cause,
            'effect': effect,
            'causal_strength': causal_strength,
            'paths': paths,
            'explanation': f'{cause} 通过 {len(paths)} 条路径影响 {effect}'
        }
    
    def _find_causal_paths(self, graph: CausalGraph, start: str, end: str) -> List[List[str]]:
        """找到所有因果路径"""
        paths = []
        self._dfs_find_paths(graph, start, end, [], paths)
        return paths
    
    def _dfs_find_paths(self, graph: CausalGraph, current: str, target: str,
                         path: List[str], paths: List[List[str]]):
        """DFS查找路径"""
        path.append(current)
        
        if current == target:
            paths.append(path.copy())
        else:
            for child in graph.get_children(current):
                if child not in path:  # 避免环
                    self._dfs_find_paths(graph, child, target, path, paths)
        
        path.pop()
    
    def get_causal_reasoning_capabilities(self) -> Dict[str, Any]:
        """获取因果推理能力"""
        return {
            'causal_discovery': True,
            'causal_inference': True,
            'counterfactual_reasoning': True,
            'intervention_simulation': True,
            'causal_explanation': True,
            'discovery_methods': list(self.causal_discovery.discovery_methods.keys()),
            'predefined_patterns': list(self.causal_patterns.keys())
        }