"""
意识模拟（全局工作空间理论）服务
实现全局工作空间、意识状态、注意力机制、信息整合
"""

import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from collections import defaultdict, deque
from config.database import BaseMySql

try:
    import torch
    import torch.nn as nn
    import torch.nn.functional as F
    PYTORCH_AVAILABLE = True
except ImportError:
    PYTORCH_AVAILABLE = False
    print("[警告] PyTorch未安装，意识模拟功能将使用简化版本")


class ConsciousnessModule:
    """意识模块"""
    
    def __init__(self, module_id: str, module_type: str = 'perception'):
        self.module_id = module_id
        self.module_type = module_type
        self.activation_level = 0.0
        self.information = []
        self.connections = set()
        self.last_activation = datetime.now()
    
    def activate(self, level: float = 1.0):
        """激活模块"""
        self.activation_level = min(1.0, max(0.0, level))
        self.last_activation = datetime.now()
    
    def deactivate(self):
        """停用模块"""
        self.activation_level = 0.0
    
    def add_information(self, info: Dict[str, Any]):
        """添加信息"""
        self.information.append({
            'content': info,
            'timestamp': datetime.now()
        })
        
        # 限制信息数量
        if len(self.information) > 100:
            self.information = self.information[-100:]
    
    def connect_to(self, module_id: str):
        """连接到其他模块"""
        self.connections.add(module_id)
    
    def get_recent_information(self, time_window: timedelta = timedelta(seconds=5)) -> List[Dict[str, Any]]:
        """获取最近的信息"""
        now = datetime.now()
        recent = []
        
        for info in self.information:
            if now - info['timestamp'] <= time_window:
                recent.append(info)
        
        return recent
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'module_id': self.module_id,
            'module_type': self.module_type,
            'activation_level': self.activation_level,
            'num_connections': len(self.connections),
            'information_count': len(self.information),
            'last_activation': self.last_activation.isoformat()
        }


class GlobalWorkspace:
    """全局工作空间"""
    
    def __init__(self, workspace_id: str = 'default'):
        self.workspace_id = workspace_id
        self.contents = []
        self.broadcast_history = []
        self.attention_weights = {}
        self.consciousness_level = 0.0
        
        # 工作空间容量
        self.capacity = 7  # 经典的7±2规则
        self.decay_rate = 0.95
    
    def add_content(self, content: Dict[str, Any], importance: float = 0.5):
        """添加内容到工作空间"""
        # 如果工作空间已满，移除最不重要的内容
        if len(self.contents) >= self.capacity:
            self.contents.sort(key=lambda x: x.get('importance', 0.5))
            self.contents.pop(0)
        
        # 添加新内容
        content['timestamp'] = datetime.now()
        content['importance'] = importance
        content['activation'] = 1.0
        self.contents.append(content)
        
        # 更新注意力权重
        content_id = content.get('id', str(len(self.contents)))
        self.attention_weights[content_id] = importance
    
    def broadcast(self, content: Dict[str, Any]) -> Dict[str, Any]:
        """广播内容到全局工作空间"""
        # 添加到工作空间
        self.add_content(content, importance=content.get('importance', 0.5))
        
        # 记录广播历史
        self.broadcast_history.append({
            'content': content,
            'timestamp': datetime.now(),
            'workspace_state': self.get_state_summary()
        })
        
        # 限制历史记录
        if len(self.broadcast_history) > 1000:
            self.broadcast_history = self.broadcast_history[-1000:]
        
        return {
            'broadcast_success': True,
            'content_id': content.get('id'),
            'workspace_size': len(self.contents)
        }
    
    def get_contents(self) -> List[Dict[str, Any]]:
        """获取工作空间内容"""
        return self.contents.copy()
    
    def get_state_summary(self) -> Dict[str, Any]:
        """获取工作空间状态摘要"""
        return {
            'workspace_id': self.workspace_id,
            'num_contents': len(self.contents),
            'consciousness_level': self.consciousness_level,
            'capacity_usage': len(self.contents) / self.capacity,
            'avg_importance': np.mean([c.get('importance', 0.5) for c in self.contents]) if self.contents else 0.0,
            'total_broadcasts': len(self.broadcast_history)
        }
    
    def update_consciousness_level(self):
        """更新意识水平"""
        if not self.contents:
            self.consciousness_level = 0.0
            return
        
        # 基于内容的重要性计算意识水平
        importances = [c.get('importance', 0.5) for c in self.contents]
        self.consciousness_level = np.mean(importances)
    
    def decay_activations(self):
        """衰减激活"""
        for content in self.contents:
            content['activation'] *= self.decay_rate
        
        # 移除激活度太低的内容
        self.contents = [c for c in self.contents if c['activation'] > 0.1]
    
    def clear(self):
        """清空工作空间"""
        self.contents = []
        self.attention_weights = {}
        self.consciousness_level = 0.0
    
    def get_consciousness_level(self) -> float:
        """获取意识水平"""
        self.update_consciousness_level()
        return self.consciousness_level
    
    def simulate_self_awareness(self, robot_id: int) -> Dict[str, Any]:
        """模拟自我意识"""
        return {
            'robot_id': robot_id,
            'consciousness_level': self.consciousness_level,
            'self_model': {
                'identity': f'robot_{robot_id}',
                'current_state': 'active',
                'awareness_type': 'minimal'
            },
            'workspace_state': self.get_state_summary(),
            'timestamp': datetime.now().isoformat()
        }


class AttentionMechanism:
    """注意力机制"""
    
    def __init__(self, attention_id: str = 'default'):
        self.attention_id = attention_id
        self.attention_weights = {}
        self.attention_history = []
        
        # 注意力参数
        self.alpha = 0.1  # 学习率
        self.beta = 0.9   # 衰减因子
    
    def compute_attention(self, inputs: List[Dict[str, Any]],
                        context: Optional[Dict[str, Any]] = None) -> Dict[str, float]:
        """计算注意力权重"""
        if not inputs:
            return {}
        
        # 计算每个输入的注意力分数
        scores = []
        for i, input_item in enumerate(inputs):
            score = self._compute_attention_score(input_item, context)
            scores.append(score)
        
        # 转换为概率分布
        scores = np.array(scores)
        exp_scores = np.exp(scores - np.max(scores))
        probabilities = exp_scores / np.sum(exp_scores)
        
        # 更新注意力权重
        for i, input_item in enumerate(inputs):
            input_id = input_item.get('id', str(i))
            self.attention_weights[input_id] = probabilities[i]
        
        return self.attention_weights.copy()
    
    def _compute_attention_score(self, input_item: Dict[str, Any],
                                context: Optional[Dict[str, Any]] = None) -> float:
        """计算注意力分数"""
        # 基础分数
        base_score = input_item.get('importance', 0.5)
        
        # 新颖性加成
        timestamp = input_item.get('timestamp', datetime.now())
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp)
        time_diff = (datetime.now() - timestamp).total_seconds()
        novelty_bonus = max(0.0, 1.0 - time_diff / 60.0)  # 1分钟内的新鲜度
        
        # 上下文相关性
        context_bonus = 0.0
        if context:
            content = input_item.get('content', {})
            context_content = context.get('content', {})
            
            # 简化的相关性计算
            if isinstance(content, dict) and isinstance(context_content, dict):
                common_keys = set(content.keys()) & set(context_content.keys())
                context_bonus = len(common_keys) / max(len(content), 1) * 0.3
        
        return base_score + novelty_bonus * 0.3 + context_bonus
    
    def update_attention(self, feedback: Dict[str, float]):
        """根据反馈更新注意力"""
        for input_id, feedback_value in feedback.items():
            if input_id in self.attention_weights:
                # 使用反馈调整注意力权重
                self.attention_weights[input_id] = (
                    self.beta * self.attention_weights[input_id] +
                    self.alpha * feedback_value
                )
        
        # 记录历史
        self.attention_history.append({
            'timestamp': datetime.now(),
            'attention_weights': self.attention_weights.copy(),
            'feedback': feedback
        })
        
        # 限制历史记录
        if len(self.attention_history) > 1000:
            self.attention_history = self.attention_history[-1000:]
    
    def get_top_attention(self, top_k: int = 3) -> List[Tuple[str, float]]:
        """获取注意力最高的项目"""
        sorted_weights = sorted(
            self.attention_weights.items(),
            key=lambda x: x[1],
            reverse=True
        )
        return sorted_weights[:top_k]


class InformationIntegration:
    """信息整合"""
    
    def __init__(self, integration_id: str = 'default'):
        self.integration_id = integration_id
        self.integrated_information = {}
        self.integration_history = []
        
        # 整合参数
        self.integration_threshold = 0.7
        self.decay_rate = 0.99
    
    def integrate_information(self, sources: List[Dict[str, Any]],
                            integration_method: str = 'weighted_average') -> Dict[str, Any]:
        """整合信息"""
        if not sources:
            return {}
        
        # 提取内容
        contents = [s.get('content', {}) for s in sources]
        weights = [s.get('importance', 0.5) for s in sources]
        
        # 根据方法整合
        if integration_method == 'weighted_average':
            integrated = self._weighted_average_integration(contents, weights)
        elif integration_method == 'consensus':
            integrated = self._consensus_integration(contents)
        elif integration_method == 'fusion':
            integrated = self._fusion_integration(contents, weights)
        else:
            integrated = self._weighted_average_integration(contents, weights)
        
        # 记录整合历史
        self.integration_history.append({
            'timestamp': datetime.now(),
            'sources': sources,
            'integrated': integrated,
            'method': integration_method
        })
        
        # 限制历史记录
        if len(self.integration_history) > 1000:
            self.integration_history = self.integration_history[-1000:]
        
        return integrated
    
    def _weighted_average_integration(self, contents: List[Dict[str, Any]],
                                    weights: List[float]) -> Dict[str, Any]:
        """加权平均整合"""
        integrated = {}
        
        # 收集所有键
        all_keys = set()
        for content in contents:
            if isinstance(content, dict):
                all_keys.update(content.keys())
        
        # 对每个键进行加权平均
        for key in all_keys:
            values = []
            valid_weights = []
            
            for i, content in enumerate(contents):
                if isinstance(content, dict) and key in content:
                    values.append(content[key])
                    valid_weights.append(weights[i])
            
            if values:
                total_weight = sum(valid_weights)
                if total_weight > 0:
                    integrated[key] = sum(v * w for v, w in zip(values, valid_weights)) / total_weight
        
        return integrated
    
    def _consensus_integration(self, contents: List[Dict[str, Any]]) -> Dict[str, Any]:
        """共识整合"""
        integrated = {}
        
        # 收集所有键
        all_keys = set()
        for content in contents:
            if isinstance(content, dict):
                all_keys.update(content.keys())
        
        # 对每个键寻找共识
        for key in all_keys:
            values = []
            
            for content in contents:
                if isinstance(content, dict) and key in content:
                    values.append(content[key])
            
            if values:
                # 使用众数作为共识
                if all(isinstance(v, (int, float)) for v in values):
                    integrated[key] = np.median(values)
                else:
                    # 对于非数值类型，使用最常见的值
                    from collections import Counter
                    counter = Counter(values)
                    integrated[key] = counter.most_common(1)[0][0]
        
        return integrated
    
    def _fusion_integration(self, contents: List[Dict[str, Any]],
                           weights: List[float]) -> Dict[str, Any]:
        """融合整合"""
        # 简化版本：使用加权平均
        return self._weighted_average_integration(contents, weights)
    
    def get_integration_statistics(self) -> Dict[str, Any]:
        """获取整合统计"""
        return {
            'integration_id': self.integration_id,
            'total_integrations': len(self.integration_history),
            'avg_sources_per_integration': np.mean([
                len(h['sources']) for h in self.integration_history
            ]) if self.integration_history else 0.0,
            'integration_methods': list(set([
                h['method'] for h in self.integration_history
            ]))
        }


class ConsciousnessSimulationService:
    """意识模拟服务类"""
    
    def __init__(self):
        self.db = BaseMySql()
        self.global_workspaces = {}
        self.consciousness_modules = {}
        self.attention_mechanisms = {}
        self.information_integrations = {}
        
        # 意识状态
        self.consciousness_states = {
            'unconscious': 0.0,
            'preconscious': 0.3,
            'conscious': 0.7,
            'self_aware': 1.0
        }
        
        # 初始化基础模块
        self._initialize_base_modules()
    
    def _initialize_base_modules(self):
        """初始化基础模块"""
        base_modules = [
            ('perception', '感知'),
            ('memory', '记忆'),
            ('emotion', '情感'),
            ('reasoning', '推理'),
            ('action', '行动')
        ]
        
        for module_id, module_name in base_modules:
            self.consciousness_modules[module_id] = ConsciousnessModule(
                module_id, module_name
            )
    
    def get_global_workspace(self, robot_id: int,
                           workspace_id: str = 'default') -> GlobalWorkspace:
        """获取或创建全局工作空间"""
        key = f"{robot_id}_{workspace_id}"
        if key not in self.global_workspaces:
            self.global_workspaces[key] = GlobalWorkspace(workspace_id)
        return self.global_workspaces[key]
    
    def get_attention_mechanism(self, robot_id: int,
                                 attention_id: str = 'default') -> AttentionMechanism:
        """获取或创建注意力机制"""
        key = f"{robot_id}_{attention_id}"
        if key not in self.attention_mechanisms:
            self.attention_mechanisms[key] = AttentionMechanism(attention_id)
        return self.attention_mechanisms[key]
    
    def get_information_integration(self, robot_id: int,
                                   integration_id: str = 'default') -> InformationIntegration:
        """获取或创建信息整合"""
        key = f"{robot_id}_{integration_id}"
        if key not in self.information_integrations:
            self.information_integrations[key] = InformationIntegration(integration_id)
        return self.information_integrations[key]
    
    def simulate_conscious_processing(self, robot_id: int, stimuli: List[Dict[str, Any]]) -> Dict[str, Any]:
        """模拟意识处理"""
        # 获取各个组件
        workspace = self.get_global_workspace(robot_id)
        attention = self.get_attention_mechanism(robot_id)
        integration = self.get_information_integration(robot_id)
        
        # 1. 注意力分配
        attention_weights = attention.compute_attention(stimuli)
        
        # 2. 信息整合
        integrated_info = integration.integrate_information(stimuli, 'weighted_average')
        
        # 3. 广播到全局工作空间
        broadcast_result = workspace.broadcast({
            'id': f'conscious_{datetime.now().strftime("%Y%m%d_%H%M%S")}',
            'content': integrated_info,
            'importance': np.mean(list(attention_weights.values())) if attention_weights else 0.5
        })
        
        # 4. 更新意识水平
        workspace.update_consciousness_level()
        
        # 5. 激活相关模块
        for module_id, module in self.consciousness_modules.items():
            if module_id in integrated_info:
                module.activate(integrated_info[module_id])
        
        return {
            'attention_weights': attention_weights,
            'integrated_information': integrated_info,
            'broadcast_result': broadcast_result,
            'consciousness_level': workspace.consciousness_level,
            'workspace_state': workspace.get_state_summary()
        }
    
    def simulate_self_awareness(self, robot_id: int) -> Dict[str, Any]:
        """模拟自我意识"""
        workspace = self.get_global_workspace(robot_id)
        
        # 获取工作空间内容
        contents = workspace.get_contents()
        
        # 分析自我意识水平
        self_awareness_level = self._calculate_self_awareness_level(contents)
        
        # 创建自我模型
        self_model = self._create_self_model(robot_id, contents)
        
        return {
            'self_awareness_level': self_awareness_level,
            'self_model': self_model,
            'consciousness_state': self._determine_consciousness_state(self_awareness_level),
            'workspace_contents': len(contents)
        }
    
    def _calculate_self_awareness_level(self, contents: List[Dict[str, Any]]) -> float:
        """计算自我意识水平"""
        if not contents:
            return 0.0
        
        factors = []
        
        # 内容数量
        content_factor = min(len(contents) / 7.0, 1.0)
        factors.append(content_factor)
        
        # 内容重要性
        avg_importance = np.mean([c.get('importance', 0.5) for c in contents])
        factors.append(avg_importance)
        
        # 内容多样性
        content_types = set()
        for content in contents:
            content_data = content.get('content', {})
            if isinstance(content_data, dict):
                content_types.update(content_data.keys())
        diversity_factor = min(len(content_types) / 5.0, 1.0)
        factors.append(diversity_factor)
        
        return np.mean(factors)
    
    def _create_self_model(self, robot_id: int, contents: List[Dict[str, Any]]) -> Dict[str, Any]:
        """创建自我模型"""
        self_model = {
            'robot_id': robot_id,
            'timestamp': datetime.now().isoformat(),
            'capabilities': [],
            'preferences': {},
            'goals': [],
            'beliefs': []
        }
        
        # 从内容中提取信息
        for content in contents:
            content_data = content.get('content', {})
            if isinstance(content_data, dict):
                # 提取能力
                if 'capability' in content_data:
                    self_model['capabilities'].append(content_data['capability'])
                
                # 提取偏好
                if 'preference' in content_data:
                    key = list(content_data['preference'].keys())[0]
                    self_model['preferences'][key] = content_data['preference'][key]
                
                # 提取目标
                if 'goal' in content_data:
                    self_model['goals'].append(content_data['goal'])
                
                # 提取信念
                if 'belief' in content_data:
                    self_model['beliefs'].append(content_data['belief'])
        
        return self_model
    
    def _determine_consciousness_state(self, awareness_level: float) -> str:
        """确定意识状态"""
        if awareness_level < 0.3:
            return 'unconscious'
        elif awareness_level < 0.6:
            return 'preconscious'
        elif awareness_level < 0.9:
            return 'conscious'
        else:
            return 'self_aware'
    
    def update_attention_with_feedback(self, robot_id: int, feedback: Dict[str, float]):
        """根据反馈更新注意力"""
        attention = self.get_attention_mechanism(robot_id)
        attention.update_attention(feedback)
    
    def decay_consciousness(self, robot_id: int):
        """衰减意识"""
        workspace = self.get_global_workspace(robot_id)
        workspace.decay_activations()
        workspace.update_consciousness_level()
    
    def get_consciousness_simulation_capabilities(self) -> Dict[str, Any]:
        """获取意识模拟能力"""
        return {
            'global_workspace': True,
            'attention_mechanism': True,
            'information_integration': True,
            'self_awareness': True,
            'consciousness_states': list(self.consciousness_states.keys()),
            'base_modules': list(self.consciousness_modules.keys()),
            'total_workspaces': len(self.global_workspaces),
            'total_modules': len(self.consciousness_modules)
        }