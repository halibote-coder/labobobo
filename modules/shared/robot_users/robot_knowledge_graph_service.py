"""
知识图谱构建与推理服务
构建机器人的世界知识模型，支持实体关系抽取、知识推理、常识推理
"""

import json
import numpy as np
from datetime import datetime
from typing import Dict, List, Any, Optional, Set, Tuple
from collections import defaultdict
from config.database import BaseMySql

try:
    import networkx as nx
    NETWORKX_AVAILABLE = True
except ImportError:
    NETWORKX_AVAILABLE = False
    print("[警告] networkx未安装，知识图谱功能将使用简化版本")


class KnowledgeGraph:
    """知识图谱类"""
    
    def __init__(self):
        if NETWORKX_AVAILABLE:
            self.graph = nx.DiGraph()
        else:
            self.graph = None
            self.nodes = {}
            self.edges = defaultdict(list)
        
        # 实体类型
        self.entity_types = {
            'PERSON': '人物',
            'LOCATION': '地点',
            'ORGANIZATION': '组织',
            'EVENT': '事件',
            'CONCEPT': '概念',
            'OBJECT': '物体',
            'TIME': '时间',
            'EMOTION': '情感',
            'ACTION': '动作'
        }
        
        # 关系类型
        self.relation_types = {
            'is_a': '是一种',
            'part_of': '是...的一部分',
            'located_at': '位于',
            'works_at': '在...工作',
            'friend_of': '是...的朋友',
            'likes': '喜欢',
            'dislikes': '不喜欢',
            'causes': '导致',
            'prevents': '防止',
            'enables': '使能',
            'requires': '需要',
            'similar_to': '类似于',
            'opposite_of': '相反于',
            'related_to': '相关于',
            'happens_at': '发生在',
            'participates_in': '参与',
            'owns': '拥有',
            'created_by': '由...创建',
            'used_for': '用于',
            'has_property': '具有属性',
            'experiences': '经历',
            'expresses': '表达'
        }
    
    def add_entity(self, entity_id: str, entity_type: str, 
                   properties: Optional[Dict[str, Any]] = None):
        """添加实体"""
        if NETWORKX_AVAILABLE:
            self.graph.add_node(entity_id, type=entity_type, 
                              properties=properties or {})
        else:
            self.nodes[entity_id] = {
                'type': entity_type,
                'properties': properties or {}
            }
    
    def add_relation(self, source: str, relation: str, target: str,
                    properties: Optional[Dict[str, Any]] = None):
        """添加关系"""
        if NETWORKX_AVAILABLE:
            self.graph.add_edge(source, target, relation=relation,
                              properties=properties or {})
        else:
            self.edges[source].append({
                'target': target,
                'relation': relation,
                'properties': properties or {}
            })
    
    def get_entity(self, entity_id: str) -> Optional[Dict[str, Any]]:
        """获取实体"""
        if NETWORKX_AVAILABLE:
            if entity_id in self.graph:
                return self.graph.nodes[entity_id]
        else:
            return self.nodes.get(entity_id)
        return None
    
    def get_relations(self, entity_id: str, 
                      relation_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """获取实体的关系"""
        relations = []
        
        if NETWORKX_AVAILABLE:
            if entity_id in self.graph:
                for _, target, data in self.graph.out_edges(entity_id, data=True):
                    if relation_type is None or data.get('relation') == relation_type:
                        relations.append({
                            'target': target,
                            'relation': data.get('relation'),
                            'properties': data.get('properties', {})
                        })
        else:
            for edge in self.edges.get(entity_id, []):
                if relation_type is None or edge['relation'] == relation_type:
                    relations.append(edge)
        
        return relations
    
    def find_path(self, source: str, target: str, 
                   max_length: int = 5) -> List[List[str]]:
        """查找实体之间的路径"""
        if NETWORKX_AVAILABLE:
            try:
                paths = list(nx.all_simple_paths(self.graph, source, target, 
                                               cutoff=max_length))
                return paths
            except nx.NetworkXNoPath:
                return []
        else:
            return self._simple_find_path(source, target, max_length)
    
    def _simple_find_path(self, source: str, target: str, 
                           max_length: int) -> List[List[str]]:
        """简化的路径查找（降级方案）"""
        paths = []
        visited = set()
        
        def dfs(current, path, depth):
            if depth > max_length:
                return
            if current == target:
                paths.append(path[:])
                return
            
            if current in visited:
                return
            visited.add(current)
            
            for edge in self.edges.get(current, []):
                dfs(edge['target'], path + [edge['target']], depth + 1)
            
            visited.remove(current)
        
        dfs(source, [source], 0)
        return paths
    
    def find_neighbors(self, entity_id: str, 
                      hops: int = 1) -> Set[str]:
        """查找邻居实体"""
        neighbors = set()
        
        if NETWORKX_AVAILABLE:
            if entity_id in self.graph:
                neighbors = set(nx.single_source_shortest_path_length(
                    self.graph, entity_id, cutoff=hops
                ).keys())
                neighbors.discard(entity_id)
        else:
            current_level = {entity_id}
            for _ in range(hops):
                next_level = set()
                for node in current_level:
                    for edge in self.edges.get(node, []):
                        next_level.add(edge['target'])
                neighbors.update(next_level)
                current_level = next_level
        
        return neighbors
    
    def compute_similarity(self, entity1: str, entity2: str) -> float:
        """计算实体相似度"""
        if NETWORKX_AVAILABLE:
            # 使用Jaccard相似度
            neighbors1 = set(self.graph.neighbors(entity1))
            neighbors2 = set(self.graph.neighbors(entity2))
            
            intersection = neighbors1 & neighbors2
            union = neighbors1 | neighbors2
            
            if len(union) == 0:
                return 0.0
            
            return len(intersection) / len(union)
        else:
            return self._simple_similarity(entity1, entity2)
    
    def _simple_similarity(self, entity1: str, entity2: str) -> float:
        """简化的相似度计算（降级方案）"""
        neighbors1 = set()
        for edge in self.edges.get(entity1, []):
            neighbors1.add(edge['target'])
        
        neighbors2 = set()
        for edge in self.edges.get(entity2, []):
            neighbors2.add(edge['target'])
        
        intersection = neighbors1 & neighbors2
        union = neighbors1 | neighbors2
        
        if len(union) == 0:
            return 0.0
        
        return len(intersection) / len(union)
    
    def query(self, query_type: str, **kwargs) -> List[Dict[str, Any]]:
        """查询知识图谱"""
        results = []
        
        if query_type == 'entities_by_type':
            entity_type = kwargs.get('entity_type')
            if NETWORKX_AVAILABLE:
                for node, data in self.graph.nodes(data=True):
                    if data.get('type') == entity_type:
                        results.append({'id': node, 'data': data})
            else:
                for entity_id, entity_data in self.nodes.items():
                    if entity_data.get('type') == entity_type:
                        results.append({'id': entity_id, 'data': entity_data})
        
        elif query_type == 'relations_by_type':
            relation_type = kwargs.get('relation_type')
            if NETWORKX_AVAILABLE:
                for source, target, data in self.graph.edges(data=True):
                    if data.get('relation') == relation_type:
                        results.append({
                            'source': source,
                            'target': target,
                            'data': data
                        })
            else:
                for source, edges in self.edges.items():
                    for edge in edges:
                        if edge['relation'] == relation_type:
                            results.append({
                                'source': source,
                                'target': edge['target'],
                                'data': edge
                            })
        
        elif query_type == 'connected_entities':
            entity_id = kwargs.get('entity_id')
            max_hops = kwargs.get('max_hops', 2)
            neighbors = self.find_neighbors(entity_id, hops=max_hops)
            
            for neighbor in neighbors:
                entity_data = self.get_entity(neighbor)
                if entity_data:
                    results.append({'id': neighbor, 'data': entity_data})
        
        return results
    
    def export_graph(self) -> Dict[str, Any]:
        """导出图谱"""
        if NETWORKX_AVAILABLE:
            return nx.node_link_data(self.graph)
        else:
            return {
                'nodes': self.nodes,
                'edges': [{'source': k, **v} for k, edges in self.edges.items() 
                           for v in edges]
            }
    
    def import_graph(self, graph_data: Dict[str, Any]):
        """导入图谱"""
        if NETWORKX_AVAILABLE:
            self.graph = nx.node_link_graph(graph_data)
        else:
            self.nodes = graph_data.get('nodes', {})
            self.edges = defaultdict(list)
            for edge in graph_data.get('edges', []):
                source = edge['source']
                self.edges[source].append({
                    'target': edge['target'],
                    'relation': edge['relation'],
                    'properties': edge.get('properties', {})
                })


class KnowledgeReasoner:
    """知识推理器"""
    
    def __init__(self, knowledge_graph: KnowledgeGraph):
        self.kg = knowledge_graph
        
        # 推理规则
        self.rules = [
            self._transitivity_rule,
            self._symmetry_rule,
            self._inverse_rule,
            self._property_inheritance_rule
        ]
    
    def _transitivity_rule(self, entity1: str, entity2: str, 
                          entity3: str) -> Optional[Dict[str, Any]]:
        """传递性规则"""
        relations = self.kg.get_relations(entity1)
        for rel in relations:
            if rel['relation'] in ['is_a', 'part_of', 'located_at']:
                intermediate = rel['target']
                intermediate_relations = self.kg.get_relations(intermediate)
                
                for int_rel in intermediate_relations:
                    if int_rel['relation'] == rel['relation']:
                        return {
                            'rule': 'transitivity',
                            'inference': (entity1, rel['relation'], int_rel['target']),
                            'confidence': 0.8
                        }
        return None
    
    def _symmetry_rule(self, entity1: str, entity2: str) -> Optional[Dict[str, Any]]:
        """对称性规则"""
        relations = self.kg.get_relations(entity1, 'friend_of')
        for rel in relations:
            if rel['target'] == entity2:
                return {
                    'rule': 'symmetry',
                    'inference': (entity2, 'friend_of', entity1),
                    'confidence': 0.9
                }
        return None
    
    def _inverse_rule(self, entity1: str, entity2: str) -> Optional[Dict[str, Any]]:
        """逆关系规则"""
        inverse_relations = {
            'likes': 'dislikes',
            'dislikes': 'likes',
            'causes': 'prevents',
            'prevents': 'causes'
        }
        
        relations = self.kg.get_relations(entity1)
        for rel in relations:
            if rel['target'] == entity2 and rel['relation'] in inverse_relations:
                return {
                    'rule': 'inverse',
                    'inference': (entity2, inverse_relations[rel['relation']], entity1),
                    'confidence': 0.7
                }
        return None
    
    def _property_inheritance_rule(self, entity: str) -> List[Dict[str, Any]]:
        """属性继承规则"""
        inferences = []
        
        relations = self.kg.get_relations(entity, 'is_a')
        for rel in relations:
            parent = rel['target']
            parent_relations = self.kg.get_relations(parent)
            
            for parent_rel in parent_relations:
                if parent_rel['relation'] in ['has_property', 'located_at']:
                    inferences.append({
                        'rule': 'property_inheritance',
                        'inference': (entity, parent_rel['relation'], parent_rel['target']),
                        'confidence': 0.6
                    })
        
        return inferences
    
    def infer(self, entity: str, max_depth: int = 3) -> List[Dict[str, Any]]:
        """推理"""
        inferences = []
        
        for rule in self.rules:
            try:
                if rule.__name__ == '_property_inheritance_rule':
                    rule_inferences = rule(entity)
                    inferences.extend(rule_inferences)
                else:
                    neighbors = self.kg.find_neighbors(entity, hops=1)
                    for neighbor in neighbors:
                        rule_inference = rule(entity, neighbor)
                        if rule_inference:
                            inferences.append(rule_inference)
            except Exception as e:
                print(f"[推理] 规则{rule.__name__}执行失败: {str(e)}")
        
        return inferences
    
    def explain(self, entity1: str, entity2: str) -> Dict[str, Any]:
        """解释实体关系"""
        paths = self.kg.find_path(entity1, entity2, max_length=3)
        
        if not paths:
            return {
                'explanation': f'{entity1}和{entity2}之间没有直接关系',
                'paths': [],
                'confidence': 0.0
            }
        
        # 选择最短路径
        shortest_path = min(paths, key=len)
        
        # 构建解释
        explanation_parts = []
        for i in range(len(shortest_path) - 1):
            source = shortest_path[i]
            target = shortest_path[i + 1]
            
            relations = self.kg.get_relations(source)
            for rel in relations:
                if rel['target'] == target:
                    relation_name = self.kg.relation_types.get(
                        rel['relation'], rel['relation']
                    )
                    explanation_parts.append(f'{source}{relation_name}{target}')
                    break
        
        explanation = ' -> '.join(explanation_parts)
        
        return {
            'explanation': explanation,
            'paths': paths,
            'confidence': 1.0 / len(shortest_path)
        }


class KnowledgeGraphService:
    """知识图谱服务类"""
    
    def __init__(self):
        self.db = BaseMySql()
        self.knowledge_graphs = {}
        self.reasoners = {}
    
    def get_graph(self, robot_id: int) -> KnowledgeGraph:
        """获取或创建知识图谱"""
        if robot_id not in self.knowledge_graphs:
            self.knowledge_graphs[robot_id] = KnowledgeGraph()
            self.reasoners[robot_id] = KnowledgeReasoner(self.knowledge_graphs[robot_id])
            
            # 从数据库加载知识
            self._load_knowledge_from_db(robot_id)
        
        return self.knowledge_graphs[robot_id]
    
    def _load_knowledge_from_db(self, robot_id: int):
        """从数据库加载知识"""
        # 获取学习记录中的知识
        learnings = self.db.query(
            '''SELECT * FROM robot_learning 
            WHERE robot_id = %s 
            AND learning_type IN ('knowledge', 'fact', 'concept')
            ORDER BY importance DESC 
            LIMIT 100''',
            (robot_id,)
        )
        
        graph = self.knowledge_graphs[robot_id]
        
        for learning in learnings:
            try:
                content = learning['content']
                
                # 简化的实体和关系抽取
                self._extract_and_add_knowledge(graph, robot_id, content)
                
            except Exception as e:
                print(f"[知识图谱] 加载知识失败: {str(e)}")
    
    def _extract_and_add_knowledge(self, graph: KnowledgeGraph, robot_id: int, 
                                   text: str):
        """提取并添加知识"""
        # 简化的实体识别
        entities = self._simple_entity_extraction(text)
        
        # 添加实体
        for entity in entities:
            entity_id = f"{robot_id}_{entity['text']}"
            graph.add_entity(entity_id, entity['type'], 
                          properties={'text': entity['text']})
        
        # 添加关系（简化）
        if len(entities) >= 2:
            for i in range(len(entities) - 1):
                source_id = f"{robot_id}_{entities[i]['text']}"
                target_id = f"{robot_id}_{entities[i+1]['text']}"
                
                # 根据上下文推断关系
                relation = self._infer_relation(text, entities[i], entities[i+1])
                graph.add_relation(source_id, relation, target_id)
    
    def _simple_entity_extraction(self, text: str) -> List[Dict[str, str]]:
        """简化的实体抽取"""
        entities = []
        
        # 预定义实体模式
        patterns = {
            'PERSON': ['我', '你', '他', '她', '朋友', '同事', '家人'],
            'LOCATION': ['北京', '上海', '广州', '深圳', '杭州', '公司', '家'],
            'ORGANIZATION': ['公司', '学校', '医院', '银行', '政府'],
            'EVENT': ['会议', '聚会', '旅行', '活动', '项目'],
            'CONCEPT': ['学习', '工作', '生活', '爱情', '友情', '健康'],
            'OBJECT': ['电脑', '手机', '书', '车', '房子'],
            'EMOTION': ['开心', '难过', '生气', '担心', '喜欢', '讨厌'],
            'ACTION': ['做', '去', '看', '听', '说', '写', '读']
        }
        
        for entity_type, keywords in patterns.items():
            for keyword in keywords:
                if keyword in text:
                    entities.append({
                        'text': keyword,
                        'type': entity_type
                    })
        
        return entities
    
    def _infer_relation(self, text: str, entity1: Dict[str, str], 
                        entity2: Dict[str, str]) -> str:
        """推断关系"""
        # 简化的关系推断
        type1 = entity1['type']
        type2 = entity2['type']
        
        # 基于实体类型的关系映射
        relation_map = {
            ('PERSON', 'PERSON'): 'friend_of',
            ('PERSON', 'LOCATION'): 'located_at',
            ('PERSON', 'ORGANIZATION'): 'works_at',
            ('PERSON', 'EVENT'): 'participates_in',
            ('PERSON', 'EMOTION'): 'experiences',
            ('PERSON', 'ACTION'): 'likes',
            ('LOCATION', 'EVENT'): 'happens_at',
            ('ORGANIZATION', 'PERSON'): 'created_by',
            ('CONCEPT', 'CONCEPT'): 'related_to'
        }
        
        return relation_map.get((type1, type2), 'related_to')
    
    def add_knowledge(self, robot_id: int, text: str, 
                      source_type: str = 'user_input') -> Dict[str, Any]:
        """添加知识"""
        graph = self.get_graph(robot_id)
        
        # 提取并添加知识
        self._extract_and_add_knowledge(graph, robot_id, text)
        
        # 记录到数据库
        try:
            from modules.shared.robot_users.robot_learning_service import RobotLearningService
            learning_service = RobotLearningService()
            
            learning_service.add_learning(
                robot_id=robot_id,
                learning_type='knowledge',
                content=text,
                source_type=source_type,
                emotion='neutral',
                importance=7
            )
        except Exception as e:
            print(f"[知识图谱] 记录知识失败: {str(e)}")
        
        return {
            'success': True,
            'message': '知识添加成功',
            'text': text
        }
    
    def extract_entities(self, text: str) -> List[Dict[str, Any]]:
        """从文本中提取实体"""
        return self._simple_entity_extraction(text)
    
    def query_knowledge(self, robot_id: int, query_type: str, 
                         **kwargs) -> List[Dict[str, Any]]:
        """查询知识"""
        graph = self.get_graph(robot_id)
        return graph.query(query_type, **kwargs)
    
    def infer_knowledge(self, robot_id: int, entity: str) -> List[Dict[str, Any]]:
        """推理知识"""
        graph = self.get_graph(robot_id)
        reasoner = self.reasoners.get(robot_id)
        
        if not reasoner:
            return []
        
        return reasoner.infer(entity)
    
    def explain_relation(self, robot_id: int, entity1: str, 
                        entity2: str) -> Dict[str, Any]:
        """解释关系"""
        graph = self.get_graph(robot_id)
        reasoner = self.reasoners.get(robot_id)
        
        if not reasoner:
            return {'explanation': '推理器未初始化', 'confidence': 0.0}
        
        return reasoner.explain(entity1, entity2)
    
    def find_similar_entities(self, robot_id: int, entity: str, 
                              top_k: int = 5) -> List[Dict[str, Any]]:
        """查找相似实体"""
        graph = self.get_graph(robot_id)
        
        if NETWORKX_AVAILABLE:
            similarities = []
            for node in graph.graph.nodes():
                if node != entity:
                    similarity = graph.compute_similarity(entity, node)
                    similarities.append({
                        'entity': node,
                        'similarity': similarity
                    })
            
            similarities.sort(key=lambda x: x['similarity'], reverse=True)
            return similarities[:top_k]
        else:
            return []
    
    def get_graph_statistics(self, robot_id: int) -> Dict[str, Any]:
        """获取图谱统计信息"""
        graph = self.get_graph(robot_id)
        
        stats = {
            'networkx_available': NETWORKX_AVAILABLE
        }
        
        if NETWORKX_AVAILABLE:
            stats['num_nodes'] = graph.graph.number_of_nodes()
            stats['num_edges'] = graph.graph.number_of_edges()
            stats['density'] = nx.density(graph.graph)
            
            if graph.graph.number_of_nodes() > 0:
                stats['avg_degree'] = sum(dict(graph.graph.degree()).values()) / graph.graph.number_of_nodes()
            else:
                stats['avg_degree'] = 0.0
            
            # 连通性
            stats['is_connected'] = nx.is_connected(graph.graph.to_undirected())
            
            # 中心性
            if graph.graph.number_of_nodes() > 0:
                degree_centrality = nx.degree_centrality(graph.graph)
                top_nodes = sorted(degree_centrality.items(), 
                                key=lambda x: x[1], reverse=True)[:5]
                stats['top_central_nodes'] = top_nodes
            else:
                stats['top_central_nodes'] = []
        else:
            stats['num_nodes'] = len(graph.nodes)
            stats['num_edges'] = sum(len(edges) for edges in graph.edges.values())
            stats['density'] = 0.0
            stats['avg_degree'] = 0.0
            stats['is_connected'] = False
            stats['top_central_nodes'] = []
        
        return stats
    
    def save_graph(self, robot_id: int, path: str):
        """保存图谱"""
        graph = self.get_graph(robot_id)
        graph_data = graph.export_graph()
        
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(graph_data, f, ensure_ascii=False, indent=2)
    
    def load_graph(self, robot_id: int, path: str):
        """加载图谱"""
        with open(path, 'r', encoding='utf-8') as f:
            graph_data = json.load(f)
        
        graph = self.get_graph(robot_id)
        graph.import_graph(graph_data)
    
    def clear_graph(self, robot_id: int):
        """清空图谱"""
        self.knowledge_graphs[robot_id] = KnowledgeGraph()
        self.reasoners[robot_id] = KnowledgeReasoner(self.knowledge_graphs[robot_id])