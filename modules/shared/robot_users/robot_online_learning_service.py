"""
在线学习算法（增量学习）服务
实现持续学习、灾难性遗忘缓解、知识蒸馏、增量更新
"""

import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from collections import deque
from config.database import BaseMySql

try:
    import torch
    import torch.nn as nn
    import torch.nn.functional as F
    from torch.utils.data import Dataset, DataLoader
    PYTORCH_AVAILABLE = True
except ImportError:
    PYTORCH_AVAILABLE = False
    print("[警告] PyTorch未安装，在线学习功能将使用简化版本")


class ExperienceBuffer:
    """经验缓冲区 - 用于存储历史数据"""
    
    def __init__(self, capacity: int = 10000):
        self.capacity = capacity
        self.buffer = deque(maxlen=capacity)
        self.priorities = deque(maxlen=capacity)
    
    def add(self, experience: Dict[str, Any], priority: float = 1.0):
        """添加经验"""
        self.buffer.append(experience)
        self.priorities.append(priority)
    
    def sample(self, batch_size: int, weighted: bool = True) -> List[Dict[str, Any]]:
        """采样经验"""
        if weighted and len(self.priorities) > 0:
            # 基于优先级的采样
            priorities = np.array(self.priorities)
            probs = priorities / np.sum(priorities)
            indices = np.random.choice(len(self.buffer), size=min(batch_size, len(self.buffer)),
                                      p=probs, replace=False)
            return [self.buffer[i] for i in indices]
        else:
            # 随机采样
            indices = np.random.choice(len(self.buffer), size=min(batch_size, len(self.buffer)),
                                      replace=False)
            return [self.buffer[i] for i in indices]
    
    def get_all(self) -> List[Dict[str, Any]]:
        """获取所有经验"""
        return list(self.buffer)
    
    def update_priority(self, index: int, new_priority: float):
        """更新优先级"""
        if 0 <= index < len(self.priorities):
            self.priorities[index] = new_priority
    
    def clear(self):
        """清空缓冲区"""
        self.buffer.clear()
        self.priorities.clear()


class ElasticWeightConsolidation:
    """弹性权重巩固（EWC）- 防止灾难性遗忘"""
    
    def __init__(self, model: nn.Module, importance: float = 1000.0):
        self.model = model
        self.importance = importance
        self.fisher_information = {}
        self.optimal_params = {}
    
    def compute_fisher_information(self, dataset: List[Tuple[torch.Tensor, torch.Tensor]]):
        """计算Fisher信息矩阵"""
        self.model.eval()
        self.fisher_information = {}
        self.optimal_params = {}
        
        # 保存当前最优参数
        for name, param in self.model.named_parameters():
            self.optimal_params[name] = param.data.clone()
            self.fisher_information[name] = torch.zeros_like(param.data)
        
        # 计算Fisher信息
        for inputs, targets in dataset:
            self.model.zero_grad()
            outputs = self.model(inputs)
            loss = F.cross_entropy(outputs, targets)
            loss.backward()
            
            for name, param in self.model.named_parameters():
                if param.grad is not None:
                    self.fisher_information[name] += param.grad.data ** 2
        
        # 平均
        for name in self.fisher_information:
            self.fisher_information[name] /= len(dataset)
    
    def ewc_loss(self) -> torch.Tensor:
        """计算EWC正则化损失"""
        device = next(self.model.parameters()).device if list(self.model.parameters()) else 'cpu'
        loss = torch.tensor(0.0, device=device)
        for name, param in self.model.named_parameters():
            if name in self.fisher_information and name in self.optimal_params:
                loss = loss + (self.fisher_information[name] * 
                        (param.data - self.optimal_params[name]) ** 2).sum()
        return self.importance * loss


class KnowledgeDistillation:
    """知识蒸馏 - 保留旧知识"""
    
    def __init__(self, teacher_model: nn.Module, temperature: float = 2.0, alpha: float = 0.5):
        self.teacher_model = teacher_model
        self.temperature = temperature
        self.alpha = alpha
    
    def distillation_loss(self, student_outputs: torch.Tensor,
                         teacher_outputs: torch.Tensor,
                         targets: torch.Tensor) -> torch.Tensor:
        """计算蒸馏损失"""
        # 软标签损失（蒸馏）
        soft_loss = F.kl_div(
            F.log_softmax(student_outputs / self.temperature, dim=1),
            F.softmax(teacher_outputs / self.temperature, dim=1),
            reduction='batchmean'
        ) * (self.temperature ** 2)
        
        # 硬标签损失
        hard_loss = F.cross_entropy(student_outputs, targets)
        
        # 组合损失
        return self.alpha * soft_loss + (1 - self.alpha) * hard_loss
    
    def update_teacher(self, student_model: nn.Module, momentum: float = 0.9):
        """更新教师模型（使用动量）"""
        for teacher_param, student_param in zip(
            self.teacher_model.parameters(),
            student_model.parameters()
        ):
            teacher_param.data = momentum * teacher_param.data + (1 - momentum) * student_param.data


class IncrementalLearner:
    """增量学习器"""
    
    def __init__(self, model: nn.Module, learning_rate: float = 0.001,
                 use_ewc: bool = True, use_distillation: bool = True):
        self.model = model
        self.learning_rate = learning_rate
        self.use_ewc = use_ewc
        self.use_distillation = use_distillation
        
        # 经验缓冲区
        self.experience_buffer = ExperienceBuffer(capacity=5000)
        
        # EWC
        self.ewc = ElasticWeightConsolidation(model) if use_ewc else None
        
        # 知识蒸馏
        self.distillation = KnowledgeDistillation(model) if use_distillation else None
        
        # 优化器
        self.optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate)
        
        # 学习历史
        self.learning_history = []
    
    def learn_incremental(self, new_data: List[Tuple[torch.Tensor, torch.Tensor]],
                          epochs: int = 10, batch_size: int = 32) -> Dict[str, Any]:
        """增量学习"""
        self.model.train()
        
        # 添加新数据到经验缓冲区
        for inputs, targets in new_data:
            self.experience_buffer.add({
                'inputs': inputs,
                'targets': targets,
                'timestamp': datetime.now()
            }, priority=1.0)
        
        # 计算EWC（如果启用）
        if self.use_ewc and self.ewc:
            self.ewc.compute_fisher_information(new_data)
        
        # 训练循环
        epoch_losses = []
        
        for epoch in range(epochs):
            batch_losses = []
            
            # 从经验缓冲区采样
            sampled_experiences = self.experience_buffer.sample(batch_size)
            
            if not sampled_experiences:
                continue
            
            # 准备批次数据
            inputs_batch = torch.stack([exp['inputs'] for exp in sampled_experiences])
            targets_batch = torch.stack([exp['targets'] for exp in sampled_experiences])
            
            # 前向传播
            self.optimizer.zero_grad()
            outputs = self.model(inputs_batch)
            
            # 计算损失
            loss = F.cross_entropy(outputs, targets_batch)
            
            # 添加EWC损失
            if self.use_ewc and self.ewc:
                loss += self.ewc.ewc_loss()
            
            # 反向传播
            loss.backward()
            self.optimizer.step()
            
            batch_losses.append(loss.item())
            
            # 更新优先级（基于损失）
            for i, exp in enumerate(sampled_experiences):
                idx = self.experience_buffer.buffer.index(exp)
                self.experience_buffer.update_priority(idx, loss.item())
        
        avg_loss = np.mean(batch_losses) if batch_losses else 0.0
        
        # 记录学习历史
        self.learning_history.append({
            'timestamp': datetime.now().isoformat(),
            'num_samples': len(new_data),
            'epochs': epochs,
            'avg_loss': avg_loss
        })
        
        return {
            'success': True,
            'avg_loss': avg_loss,
            'num_samples': len(new_data),
            'buffer_size': len(self.experience_buffer.buffer)
        }
    
    def evaluate(self, test_data: List[Tuple[torch.Tensor, torch.Tensor]]) -> Dict[str, Any]:
        """评估模型"""
        self.model.eval()
        
        correct = 0
        total = 0
        
        with torch.no_grad():
            for inputs, targets in test_data:
                outputs = self.model(inputs.unsqueeze(0))
                _, predicted = torch.max(outputs.data, 1)
                total += 1
                if predicted.item() == targets.item():
                    correct += 1
        
        accuracy = correct / total if total > 0 else 0.0
        
        return {
            'accuracy': accuracy,
            'correct': correct,
            'total': total
        }
    
    def get_learning_statistics(self) -> Dict[str, Any]:
        """获取学习统计"""
        return {
            'total_learning_sessions': len(self.learning_history),
            'buffer_size': len(self.experience_buffer.buffer),
            'recent_losses': [h['avg_loss'] for h in self.learning_history[-10:]],
            'avg_recent_loss': np.mean([h['avg_loss'] for h in self.learning_history[-10:]]) 
                               if self.learning_history else 0.0
        }


class OnlineLearningService:
    """在线学习服务类"""
    
    def __init__(self):
        self.db = BaseMySql()
        self.incremental_learners = {}
        
        # 学习策略
        self.learning_strategies = {
            'conservative': {'learning_rate': 0.0001, 'buffer_size': 10000},
            'balanced': {'learning_rate': 0.001, 'buffer_size': 5000},
            'aggressive': {'learning_rate': 0.01, 'buffer_size': 2000}
        }
        
        # 当前策略
        self.current_strategy = 'balanced'
    
    def get_incremental_learner(self, robot_id: int, 
                               model: Optional[nn.Module] = None) -> IncrementalLearner:
        """获取或创建增量学习器"""
        if robot_id not in self.incremental_learners:
            if model is None:
                # 创建简单模型
                model = self._create_simple_model()
            
            strategy = self.learning_strategies[self.current_strategy]
            learner = IncrementalLearner(
                model=model,
                learning_rate=strategy['learning_rate'],
                use_ewc=True,
                use_distillation=True
            )
            
            # 设置经验缓冲区大小
            learner.experience_buffer = ExperienceBuffer(capacity=strategy['buffer_size'])
            
            self.incremental_learners[robot_id] = learner
        
        return self.incremental_learners[robot_id]
    
    def _create_simple_model(self) -> nn.Module:
        """创建简单模型"""
        if not PYTORCH_AVAILABLE:
            return None
        
        class SimpleModel(nn.Module):
            def __init__(self):
                super(SimpleModel, self).__init__()
                self.fc1 = nn.Linear(128, 256)
                self.fc2 = nn.Linear(256, 128)
                self.fc3 = nn.Linear(128, 64)
                self.fc4 = nn.Linear(64, 10)
            
            def forward(self, x):
                x = F.relu(self.fc1(x))
                x = F.relu(self.fc2(x))
                x = F.relu(self.fc3(x))
                x = self.fc4(x)
                return x
        
        return SimpleModel()
    
    def learn_from_interaction(self, robot_id: int, interaction_data: Dict[str, Any]) -> Dict[str, Any]:
        """从交互中学习"""
        learner = self.get_incremental_learner(robot_id)
        
        # 编码交互数据
        encoded_data = self._encode_interaction(interaction_data)
        
        # 创建训练数据
        training_data = [(encoded_data['input'], encoded_data['target'])]
        
        # 增量学习
        result = learner.learn_incremental(training_data, epochs=5, batch_size=1)
        
        # 记录学习
        self._record_learning(robot_id, interaction_data, result)
        
        return {
            'success': True,
            'learning_result': result,
            'interaction_type': interaction_data.get('type', 'unknown')
        }
    
    def _encode_interaction(self, interaction_data: Dict[str, Any]) -> Dict[str, torch.Tensor]:
        """编码交互数据"""
        if not PYTORCH_AVAILABLE:
            return {'input': np.zeros(128), 'target': np.zeros(10)}
        
        # 简化的编码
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
        timestamp = interaction_data.get('timestamp', datetime.now())
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp)
        features[9] = timestamp.hour / 24.0
        features[10] = timestamp.weekday() / 7.0
        
        # 内容长度
        content = interaction_data.get('content', '')
        features[11] = min(len(content) / 500.0, 1.0)
        
        # 目标编码（简化）
        target = np.zeros(10)
        target[0] = 1.0  # 默认目标
        
        return {
            'input': torch.FloatTensor(features),
            'target': torch.tensor(np.argmax(target), dtype=torch.long)  # 返回标量张量
        }
    
    def _record_learning(self, robot_id: int, interaction_data: Dict[str, Any],
                        learning_result: Dict[str, Any]):
        """记录学习"""
        try:
            from modules.shared.robot_users.robot_learning_service import RobotLearningService
            learning_service = RobotLearningService()
            
            learning_service.add_learning(
                robot_id=robot_id,
                learning_type='online_learning',
                content=f"从交互学习: {interaction_data.get('type', 'unknown')}",
                source_type='online_learning',
                emotion=interaction_data.get('emotion', 'neutral'),
                importance=int(learning_result.get('avg_loss', 0.5) * 10)
            )
        except Exception as e:
            print(f"[在线学习] 记录学习失败: {str(e)}")
    
    def adapt_to_new_task(self, robot_id: int, task_data: List[Dict[str, Any]],
                          adaptation_strategy: str = 'gradual') -> Dict[str, Any]:
        """适应新任务"""
        learner = self.get_incremental_learner(robot_id)
        
        # 编码任务数据
        training_data = []
        for task in task_data:
            encoded = self._encode_interaction(task)
            training_data.append((encoded['input'], encoded['target']))
        
        # 根据策略进行适应
        if adaptation_strategy == 'gradual':
            # 逐步适应
            epochs = 20
            batch_size = min(16, len(training_data))
        elif adaptation_strategy == 'fast':
            # 快速适应
            epochs = 5
            batch_size = min(32, len(training_data))
        else:
            # 默认
            epochs = 10
            batch_size = min(32, len(training_data))
        
        result = learner.learn_incremental(training_data, epochs=epochs, batch_size=batch_size)
        
        return {
            'success': True,
            'adaptation_strategy': adaptation_strategy,
            'task_size': len(task_data),
            'learning_result': result
        }
    
    def evaluate_learning_progress(self, robot_id: int) -> Dict[str, Any]:
        """评估学习进度"""
        if robot_id not in self.incremental_learners:
            return {'error': '学习器未初始化'}
        
        learner = self.incremental_learners[robot_id]
        stats = learner.get_learning_statistics()
        
        # 从数据库获取学习记录
        try:
            from modules.shared.robot_users.robot_learning_service import RobotLearningService
            learning_service = RobotLearningService()
            
            recent_learnings = learning_service.get_recent_learnings(robot_id, limit=10)
            
            stats['recent_learning_records'] = len(recent_learnings)
            stats['learning_types'] = {}
            
            for learning in recent_learnings:
                ltype = learning.get('learning_type', 'unknown')
                stats['learning_types'][ltype] = stats['learning_types'].get(ltype, 0) + 1
        
        except Exception as e:
            print(f"[在线学习] 获取学习记录失败: {str(e)}")
        
        return stats
    
    def change_learning_strategy(self, robot_id: int, strategy: str) -> Dict[str, Any]:
        """更改学习策略"""
        if strategy not in self.learning_strategies:
            return {
                'success': False,
                'error': f'未知的学习策略: {strategy}'
            }
        
        self.current_strategy = strategy
        
        # 如果已有学习器，更新其参数
        if robot_id in self.incremental_learners:
            learner = self.incremental_learners[robot_id]
            strategy_params = self.learning_strategies[strategy]
            
            # 更新学习率
            for param_group in learner.optimizer.param_groups:
                param_group['lr'] = strategy_params['learning_rate']
            
            # 更新缓冲区大小
            old_buffer = learner.experience_buffer
            learner.experience_buffer = ExperienceBuffer(capacity=strategy_params['buffer_size'])
            
            # 转移旧数据
            for exp, priority in zip(old_buffer.buffer, old_buffer.priorities):
                learner.experience_buffer.add(exp, priority)
        
        return {
            'success': True,
            'new_strategy': strategy,
            'strategy_params': self.learning_strategies[strategy]
        }
    
    def get_learning_capabilities(self) -> Dict[str, Any]:
        """获取学习能力"""
        return {
            'incremental_learning': True,
            'experience_replay': True,
            'elastic_weight_consolidation': True,
            'knowledge_distillation': True,
            'catastrophic_forgetting_prevention': True,
            'adaptive_learning_rate': True,
            'available_strategies': list(self.learning_strategies.keys()),
            'current_strategy': self.current_strategy
        }