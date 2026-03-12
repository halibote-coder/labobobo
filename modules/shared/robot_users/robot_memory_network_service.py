"""
神经图灵机（NTM）和差分神经计算机（DNC）记忆网络服务
实现外部记忆、内容寻址、位置寻址、记忆写入/读取操作
"""

import numpy as np
from datetime import datetime
from typing import Dict, List, Any, Tuple, Optional
from config.database import BaseMySql

try:
    import torch
    import torch.nn as nn
    import torch.nn.functional as F
    PYTORCH_AVAILABLE = True
    
    class NTMController(nn.Module):
        """NTM控制器"""
        
        def __init__(self, input_size: int, output_size: int,
                     controller_hidden_size: int = 256,
                     memory_size: int = 128, word_size: int = 20,
                     num_read_heads: int = 4, num_write_heads: int = 1):
            super(NTMController, self).__init__()
            
            self.input_size = input_size
            self.output_size = output_size
            self.memory_size = memory_size
            self.word_size = word_size
            self.num_read_heads = num_read_heads
            self.num_write_heads = num_write_heads
            
            # 外部记忆
            self.external_memory = ExternalMemory(
                memory_size, word_size, num_read_heads, num_write_heads
            )
            
            # 控制器LSTM
            self.controller = nn.LSTM(
                input_size + num_read_heads * word_size,
                controller_hidden_size,
                batch_first=True
            )
            
            # 接口网络
            total_output_size = controller_hidden_size + num_read_heads * word_size
            
            # 读键网络
            self.read_keys = nn.Linear(controller_hidden_size, num_read_heads * word_size)
            self.read_strengths = nn.Linear(controller_hidden_size, num_read_heads)
            
            # 写键网络
            self.write_key = nn.Linear(controller_hidden_size, word_size)
            self.write_strength = nn.Linear(controller_hidden_size, 1)
            self.erase_vector = nn.Linear(controller_hidden_size, word_size)
            self.write_vector = nn.Linear(controller_hidden_size, word_size)
            
            # 输出网络
            self.output = nn.Linear(total_output_size, output_size)
        
        def forward(self, x: torch.Tensor, prev_read_data: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
            """前向传播"""
            batch_size = x.size(0)
            
            # 拼接输入和之前的读取数据
            controller_input = torch.cat([x, prev_read_data], dim=1)
            
            # 控制器前向传播
            controller_output, (hidden, cell) = self.controller(controller_input)
            
            # 计算接口参数
            read_keys = self.read_keys(controller_output).view(
                batch_size, self.num_read_heads, self.word_size
            )
            read_strengths = torch.sigmoid(self.read_strengths(controller_output))
            
            write_key = self.write_key(controller_output)
            write_strength = torch.sigmoid(self.write_strength(controller_output))
            erase_vector = torch.sigmoid(self.erase_vector(controller_output))
            write_vector = torch.tanh(self.write_vector(controller_output))
            
            # 记忆寻址
            read_weights = self.external_memory.content_based_addressing(
                read_keys, read_strengths
            )
            
            # 从记忆读取
            read_data = self.external_memory.read_memory(read_weights)
            
            # 写入记忆
            write_weights = write_strength.unsqueeze(1) * F.softmax(
                write_key.unsqueeze(1), dim=2
            ).squeeze(1)
            
            self.external_memory.write_memory(
                write_weights, write_vector, erase_vector
            )
            
            # 输出
            output = self.output(torch.cat([controller_output, read_data.view(batch_size, -1)], dim=1))
            
            return output, read_data
except ImportError:
    PYTORCH_AVAILABLE = False
    print("[警告] PyTorch未安装，记忆网络功能将使用简化版本")


class ExternalMemory:
    """外部记忆模块"""
    
    def __init__(self, memory_size: int = 128, word_size: int = 20,
                 num_read_heads: int = 4, num_write_heads: int = 1):
        self.memory_size = memory_size
        self.word_size = word_size
        self.num_read_heads = num_read_heads
        self.num_write_heads = num_write_heads
        
        # 记忆矩阵 [memory_size, word_size]
        self.memory = torch.zeros(memory_size, word_size) if PYTORCH_AVAILABLE else np.zeros((memory_size, word_size))
        
        # 使用权重 [memory_size]
        self.usage = torch.zeros(memory_size) if PYTORCH_AVAILABLE else np.zeros(memory_size)
        
        # 读权重 [num_read_heads, memory_size]
        self.read_weights = torch.zeros(num_read_heads, memory_size) if PYTORCH_AVAILABLE else np.zeros((num_read_heads, memory_size))
        
        # 写权重 [num_write_heads, memory_size]
        self.write_weights = torch.zeros(num_write_heads, memory_size) if PYTORCH_AVAILABLE else np.zeros((num_write_heads, memory_size))
    
    def content_based_addressing(self, keys: torch.Tensor, strengths: torch.Tensor) -> torch.Tensor:
        """基于内容的寻址"""
        if not PYTORCH_AVAILABLE:
            return self._simple_content_addressing(keys, strengths)
        
        # 计算相似度 [num_heads, memory_size]
        similarity = F.cosine_similarity(
            keys.unsqueeze(1),
            self.memory.unsqueeze(0)
        )
        
        # 应用强度
        weights = similarity * strengths.unsqueeze(1)
        
        # Softmax归一化
        weights = F.softmax(weights, dim=1)
        
        return weights
    
    def _simple_content_addressing(self, keys: np.ndarray, strengths: np.ndarray) -> np.ndarray:
        """简化的内容寻址（降级方案）"""
        num_heads = len(keys)
        weights = np.zeros((num_heads, self.memory_size))
        
        for i in range(num_heads):
            for j in range(self.memory_size):
                similarity = np.dot(keys[i], self.memory[j])
                weights[i, j] = similarity * strengths[i]
            
            # 归一化
            weights[i] = weights[i] / (np.sum(weights[i]) + 1e-8)
        
        return weights
    
    def read_memory(self, read_weights: torch.Tensor) -> torch.Tensor:
        """从记忆中读取"""
        if not PYTORCH_AVAILABLE:
            return self._simple_read_memory(read_weights)
        
        # 加权求和 [num_heads, word_size]
        read_data = torch.matmul(read_weights, self.memory)
        
        return read_data
    
    def _simple_read_memory(self, read_weights: np.ndarray) -> np.ndarray:
        """简化的记忆读取（降级方案）"""
        read_data = np.dot(read_weights, self.memory)
        return read_data
    
    def write_memory(self, write_weights: torch.Tensor, write_data: torch.Tensor,
                    erase_vector: Optional[torch.Tensor] = None):
        """写入记忆"""
        if not PYTORCH_AVAILABLE:
            self._simple_write_memory(write_weights, write_data, erase_vector)
            return
        
        # 擦除操作
        if erase_vector is not None:
            erase_matrix = 1 - torch.matmul(
                write_weights.unsqueeze(2),
                erase_vector.unsqueeze(1)
            )
            self.memory = self.memory * erase_matrix
        
        # 写入操作
        write_matrix = torch.matmul(
            write_weights.unsqueeze(2),
            write_data.unsqueeze(1)
        )
        self.memory = self.memory + write_matrix
        
        # 更新使用权重
        self.usage = torch.maximum(self.usage, write_weights.max(dim=0)[0])
    
    def _simple_write_memory(self, write_weights: np.ndarray, write_data: np.ndarray,
                            erase_vector: Optional[np.ndarray] = None):
        """简化的记忆写入（降级方案）"""
        # 擦除操作
        if erase_vector is not None:
            erase_matrix = 1 - np.outer(write_weights, erase_vector)
            self.memory = self.memory * erase_matrix
        
        # 写入操作
        write_matrix = np.outer(write_weights, write_data)
        self.memory = self.memory + write_matrix
        
        # 更新使用权重
        self.usage = np.maximum(self.usage, write_weights.max())
    
    def get_least_used_location(self) -> int:
        """获取最少使用的位置"""
        if PYTORCH_AVAILABLE:
            return torch.argmin(self.usage).item()
        else:
            return int(np.argmin(self.usage))
    
    def get_memory_state(self) -> Dict[str, Any]:
        """获取记忆状态"""
        return {
            'memory_size': self.memory_size,
            'word_size': self.word_size,
            'num_read_heads': self.num_read_heads,
            'num_write_heads': self.num_write_heads,
            'usage': self.usage.tolist() if PYTORCH_AVAILABLE else self.usage.tolist(),
            'utilization': float(torch.mean(self.usage)) if PYTORCH_AVAILABLE else float(np.mean(self.usage))
        }


class MemoryNetworkService:
    """记忆网络服务类"""
    
    def __init__(self):
        self.db = BaseMySql()
        self.ntm_controllers = {}
        self.memory_states = {}
        
        # 记忆类型
        self.memory_types = {
            'episodic': '情节记忆',
            'semantic': '语义记忆',
            'procedural': '程序记忆',
            'working': '工作记忆'
        }
        
        # 记忆重要性衰减
        self.decay_rates = {
            'episodic': 0.95,
            'semantic': 0.99,
            'procedural': 0.98,
            'working': 0.8
        }
    
    def get_ntm_controller(self, robot_id: int, input_size: int = 128,
                         output_size: int = 64) -> NTMController:
        """获取或创建NTM控制器"""
        if robot_id not in self.ntm_controllers:
            self.ntm_controllers[robot_id] = NTMController(
                input_size=input_size,
                output_size=output_size
            )
        return self.ntm_controllers[robot_id]
    
    def store_memory(self, robot_id: int, memory_type: str,
                    content: str, importance: float = 0.5,
                    context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """存储记忆"""
        # 编码内容
        content_vector = self._encode_content(content)
        
        # 存储到数据库
        try:
            from modules.shared.robot_users.robot_learning_service import RobotLearningService
            learning_service = RobotLearningService()
            
            memory_id = learning_service.add_learning(
                robot_id=robot_id,
                learning_type=memory_type,
                content=content,
                source_type='memory_network',
                emotion='neutral',
                importance=int(importance * 10)
            )
            
            # 更新记忆状态
            if robot_id not in self.memory_states:
                self.memory_states[robot_id] = {
                    'episodic': [],
                    'semantic': [],
                    'procedural': [],
                    'working': []
                }
            
            self.memory_states[robot_id][memory_type].append({
                'id': memory_id,
                'content': content,
                'vector': content_vector,
                'importance': importance,
                'context': context or {},
                'timestamp': datetime.now(),
                'access_count': 0
            })
            
            return {
                'success': True,
                'memory_id': memory_id,
                'memory_type': memory_type,
                'importance': importance
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def _encode_content(self, content: str) -> np.ndarray:
        """编码内容为向量"""
        # 简化的编码（实际应用中可以使用预训练的embedding）
        features = []
        
        # 基本特征
        features.append(len(content))
        features.append(len(content.split()))
        features.append(content.count('！') + content.count('!'))
        features.append(content.count('？') + content.count('?'))
        
        # 情感特征
        positive_words = ['开心', '快乐', '幸福', '喜欢', '爱']
        negative_words = ['难过', '伤心', '痛苦', '讨厌', '恨']
        
        features.append(sum(1 for word in positive_words if word in content))
        features.append(sum(1 for word in negative_words if word in content))
        
        # 补齐到固定长度
        while len(features) < 20:
            features.append(0.0)
        
        return np.array(features[:20], dtype=np.float32)
    
    def retrieve_memory(self, robot_id: int, query: str,
                      memory_type: Optional[str] = None,
                      top_k: int = 5) -> List[Dict[str, Any]]:
        """检索记忆"""
        if robot_id not in self.memory_states:
            return []
        
        # 编码查询
        query_vector = self._encode_content(query)
        
        # 搜索相关记忆
        all_memories = []
        
        if memory_type:
            memories = self.memory_states[robot_id].get(memory_type, [])
        else:
            # 搜索所有类型的记忆
            memories = []
            for mem_type in self.memory_states[robot_id].values():
                memories.extend(mem_type)
        
        # 计算相似度
        for memory in memories:
            similarity = self._compute_similarity(query_vector, memory['vector'])
            all_memories.append({
                'memory': memory,
                'similarity': similarity
            })
        
        # 排序并返回top_k
        all_memories.sort(key=lambda x: x['similarity'], reverse=True)
        
        # 更新访问计数
        for item in all_memories[:top_k]:
            item['memory']['access_count'] += 1
        
        return [item['memory'] for item in all_memories[:top_k]]
    
    def _compute_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """计算向量相似度"""
        # 使用余弦相似度
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)
    
    def decay_memory_importance(self, robot_id: int):
        """衰减记忆重要性"""
        if robot_id not in self.memory_states:
            return
        
        for memory_type, memories in self.memory_states[robot_id].items():
            decay_rate = self.decay_rates.get(memory_type, 0.95)
            
            for memory in memories:
                memory['importance'] *= decay_rate
                
                # 如果重要性太低，移除记忆
                if memory['importance'] < 0.01:
                    memories.remove(memory)
    
    def consolidate_memory(self, robot_id: int) -> Dict[str, Any]:
        """整合记忆"""
        if robot_id not in self.memory_states:
            return {'error': '无记忆数据'}
        
        consolidation_stats = {
            'episodic_consolidated': 0,
            'semantic_consolidated': 0,
            'total_consolidated': 0
        }
        
        # 将情节记忆整合为语义记忆
        episodic_memories = self.memory_states[robot_id].get('episodic', [])
        
        for memory in episodic_memories:
            if memory['importance'] > 0.7 and memory['access_count'] > 3:
                # 转换为语义记忆
                semantic_memory = {
                    'id': memory['id'],
                    'content': memory['content'],
                    'vector': memory['vector'],
                    'importance': memory['importance'] * 0.9,
                    'context': memory['context'],
                    'timestamp': datetime.now(),
                    'access_count': 0,
                    'source': 'consolidated_episodic'
                }
                
                self.memory_states[robot_id]['semantic'].append(semantic_memory)
                consolidation_stats['episodic_consolidated'] += 1
                consolidation_stats['semantic_consolidated'] += 1
                consolidation_stats['total_consolidated'] += 1
        
        return consolidation_stats
    
    def get_memory_statistics(self, robot_id: int) -> Dict[str, Any]:
        """获取记忆统计"""
        if robot_id not in self.memory_states:
            return {'error': '无记忆数据'}
        
        stats = {
            'total_memories': 0,
            'by_type': {},
            'avg_importance': 0.0,
            'most_accessed': None,
            'recent_memories': 0
        }
        
        now = datetime.now()
        one_day_ago = now - timedelta(days=1)
        
        for memory_type, memories in self.memory_states[robot_id].items():
            type_count = len(memories)
            stats['by_type'][memory_type] = type_count
            stats['total_memories'] += type_count
            
            # 计算平均重要性
            if memories:
                avg_imp = sum(m['importance'] for m in memories) / len(memories)
                stats['avg_importance'] += avg_imp * type_count
            
            # 找到最多访问的记忆
            for memory in memories:
                if stats['most_accessed'] is None or \
                   memory['access_count'] > stats['most_accessed']['access_count']:
                    stats['most_accessed'] = memory
                
                # 统计最近记忆
                if memory['timestamp'] > one_day_ago:
                    stats['recent_memories'] += 1
        
        # 计算总体平均重要性
        if stats['total_memories'] > 0:
            stats['avg_importance'] /= stats['total_memories']
        
        return stats
    
    def clear_working_memory(self, robot_id: int):
        """清空工作记忆"""
        if robot_id in self.memory_states:
            self.memory_states[robot_id]['working'] = []
    
    def get_ntm_controller_state(self, robot_id: int) -> Dict[str, Any]:
        """获取NTM控制器状态"""
        if robot_id not in self.ntm_controllers:
            return {'error': 'NTM控制器未初始化'}
        
        controller = self.ntm_controllers[robot_id]
        memory_state = controller.external_memory.get_memory_state()
        
        return {
            'input_size': controller.input_size,
            'output_size': controller.output_size,
            'memory_size': controller.memory_size,
            'word_size': controller.word_size,
            'num_read_heads': controller.num_read_heads,
            'num_write_heads': controller.num_write_heads,
            'memory_utilization': memory_state['utilization'],
            'memory_state': memory_state
        }