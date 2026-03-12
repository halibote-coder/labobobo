"""
元学习框架（MAML - Model-Agnostic Meta-Learning）服务
实现快速适应、少样本学习、跨任务泛化、元优化
"""

import numpy as np
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple, Callable
from collections import defaultdict
from config.database import BaseMySql

try:
    import torch
    import torch.nn as nn
    import torch.nn.functional as F
    from torch.utils.data import Dataset, DataLoader
    PYTORCH_AVAILABLE = True
except ImportError:
    PYTORCH_AVAILABLE = False
    print("[警告] PyTorch未安装，元学习功能将使用简化版本")


class MetaTask:
    """元任务类"""
    
    def __init__(self, task_id: str, support_set: List[Tuple[np.ndarray, np.ndarray]],
                 query_set: List[Tuple[np.ndarray, np.ndarray]],
                 task_type: str = 'classification'):
        self.task_id = task_id
        self.support_set = support_set
        self.query_set = query_set
        self.task_type = task_type
        self.metadata = {}
    
    def get_support_size(self) -> int:
        """获取支持集大小"""
        return len(self.support_set)
    
    def get_query_size(self) -> int:
        """获取查询集大小"""
        return len(self.query_set)
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'task_id': self.task_id,
            'support_size': self.get_support_size(),
            'query_size': self.get_query_size(),
            'task_type': self.task_type,
            'metadata': self.metadata
        }


class MAML:
    """Model-Agnostic Meta-Learning"""
    
    def __init__(self, model: nn.Module, inner_lr: float = 0.01,
                 meta_lr: float = 0.001, inner_steps: int = 5):
        self.model = model
        self.inner_lr = inner_lr
        self.meta_lr = meta_lr
        self.inner_steps = inner_steps
        
        # 元优化器
        self.meta_optimizer = torch.optim.Adam(model.parameters(), lr=meta_lr)
        
        # 任务历史
        self.task_history = []
        
        # 元学习统计
        self.meta_stats = {
            'total_tasks': 0,
            'avg_meta_loss': 0.0,
            'adaptation_success_rate': 0.0
        }
    
    def inner_loop(self, task: MetaTask) -> nn.Module:
        """内层循环 - 在单个任务上适应"""
        adapted_model = self._copy_model(self.model)
        
        if not task.support_set or len(task.support_set) == 0:
            return adapted_model
        
        inner_optimizer = torch.optim.SGD(adapted_model.parameters(), lr=self.inner_lr)
        
        support_inputs = torch.stack([torch.FloatTensor(x) for x, y in task.support_set])
        support_targets = torch.stack([torch.LongTensor([y]) for x, y in task.support_set]).squeeze()
        
        if support_targets.dim() == 0:
            support_targets = support_targets.unsqueeze(0)
        
        for _ in range(self.inner_steps):
            inner_optimizer.zero_grad()
            outputs = adapted_model(support_inputs)
            loss = F.cross_entropy(outputs, support_targets)
            loss.backward()
            inner_optimizer.step()
        
        return adapted_model
    
    def meta_update(self, tasks: List[MetaTask]) -> Dict[str, Any]:
        """元更新 - 在多个任务上更新元参数"""
        self.meta_optimizer.zero_grad()
        meta_loss = 0.0
        valid_tasks = 0
        
        for task in tasks:
            if not task.query_set or len(task.query_set) == 0:
                continue
            
            adapted_model = self.inner_loop(task)
            
            query_inputs = torch.stack([torch.FloatTensor(x) for x, y in task.query_set])
            query_targets = torch.stack([torch.LongTensor([y]) for x, y in task.query_set]).squeeze()
            
            if query_targets.dim() == 0:
                query_targets = query_targets.unsqueeze(0)
            
            query_outputs = adapted_model(query_inputs)
            query_loss = F.cross_entropy(query_outputs, query_targets)
            
            meta_loss += query_loss
            valid_tasks += 1
        
        if valid_tasks == 0:
            return {
                'meta_loss': 0.0,
                'num_tasks': len(tasks),
                'valid_tasks': 0,
                'meta_lr': self.meta_lr,
                'inner_lr': self.inner_lr
            }
        
        meta_loss = meta_loss / valid_tasks
        
        meta_loss.backward()
        self.meta_optimizer.step()
        
        self.task_history.extend(tasks)
        self.meta_stats['total_tasks'] += len(tasks)
        self.meta_stats['avg_meta_loss'] = (
            self.meta_stats['avg_meta_loss'] * 0.9 + meta_loss.item() * 0.1
        )
        
        return {
            'meta_loss': meta_loss.item(),
            'num_tasks': len(tasks),
            'valid_tasks': valid_tasks,
            'meta_lr': self.meta_lr,
            'inner_lr': self.inner_lr
        }
    
    def adapt_to_task(self, task: MetaTask, steps: Optional[int] = None) -> Tuple[nn.Module, Dict[str, Any]]:
        """适应到新任务"""
        if steps is None:
            steps = self.inner_steps
        
        adapted_model = self.inner_loop(task)
        
        if not task.query_set or len(task.query_set) == 0:
            return adapted_model, {
                'accuracy': 0.0,
                'adaptation_steps': steps,
                'task_id': task.task_id,
                'error': 'Empty query set'
            }
        
        query_inputs = torch.stack([torch.FloatTensor(x) for x, y in task.query_set])
        query_targets = torch.stack([torch.LongTensor([y]) for x, y in task.query_set]).squeeze()
        
        if query_targets.dim() == 0:
            query_targets = query_targets.unsqueeze(0)
        
        with torch.no_grad():
            query_outputs = adapted_model(query_inputs)
            _, predicted = torch.max(query_outputs.data, 1)
            accuracy = (predicted == query_targets).float().mean().item()
        
        return adapted_model, {
            'accuracy': accuracy,
            'adaptation_steps': steps,
            'task_id': task.task_id
        }
    
    def _copy_model(self, model: nn.Module) -> nn.Module:
        """复制模型"""
        # 创建相同结构的新模型
        new_model = type(model)()
        new_model.load_state_dict(model.state_dict())
        return new_model
    
    def get_meta_statistics(self) -> Dict[str, Any]:
        """获取元学习统计"""
        return {
            'total_tasks': self.meta_stats['total_tasks'],
            'avg_meta_loss': self.meta_stats['avg_meta_loss'],
            'adaptation_success_rate': self.meta_stats['adaptation_success_rate'],
            'inner_lr': self.inner_lr,
            'meta_lr': self.meta_lr,
            'inner_steps': self.inner_steps,
            'task_history_size': len(self.task_history)
        }


class PrototypicalNetworks:
    """原型网络 - 另一种元学习方法"""
    
    def __init__(self, embedding_dim: int = 128, num_classes: int = 5):
        self.embedding_dim = embedding_dim
        self.num_classes = num_classes
        
        # 嵌入网络
        if PYTORCH_AVAILABLE:
            self.embedding_network = nn.Sequential(
                nn.Linear(128, 256),
                nn.ReLU(),
                nn.Linear(256, embedding_dim)
            )
        else:
            self.embedding_network = None
    
    def compute_prototypes(self, support_set: List[Tuple[np.ndarray, np.ndarray]]) -> Dict[int, np.ndarray]:
        """计算原型"""
        class_embeddings = defaultdict(list)
        
        for x, y in support_set:
            if PYTORCH_AVAILABLE:
                with torch.no_grad():
                    x_tensor = torch.FloatTensor(x)
                    embedding = self.embedding_network(x_tensor).numpy()
            else:
                embedding = x[:self.embedding_dim]
            
            class_embeddings[int(y)].append(embedding)
        
        # 计算每个类的原型（均值）
        prototypes = {}
        for class_id, embeddings in class_embeddings.items():
            prototypes[class_id] = np.mean(embeddings, axis=0)
        
        return prototypes
    
    def classify(self, query: np.ndarray, prototypes: Dict[int, np.ndarray]) -> Tuple[int, float]:
        """分类查询样本"""
        if PYTORCH_AVAILABLE:
            with torch.no_grad():
                query_tensor = torch.FloatTensor(query)
                query_embedding = self.embedding_network(query_tensor).numpy()
        else:
            query_embedding = query[:self.embedding_dim]
        
        # 计算到每个原型的距离
        distances = {}
        for class_id, prototype in prototypes.items():
            distance = np.linalg.norm(query_embedding - prototype)
            distances[class_id] = distance
        
        # 返回最近的类
        predicted_class = min(distances, key=distances.get)
        confidence = 1.0 / (1.0 + distances[predicted_class])
        
        return predicted_class, confidence
    
    def evaluate(self, query_set: List[Tuple[np.ndarray, np.ndarray]],
                 prototypes: Dict[int, np.ndarray]) -> Dict[str, Any]:
        """评估原型网络"""
        correct = 0
        total = len(query_set)
        confidences = []
        
        for x, y in query_set:
            predicted, confidence = self.classify(x, prototypes)
            if predicted == int(y):
                correct += 1
            confidences.append(confidence)
        
        accuracy = correct / total if total > 0 else 0.0
        avg_confidence = np.mean(confidences) if confidences else 0.0
        
        return {
            'accuracy': accuracy,
            'correct': correct,
            'total': total,
            'avg_confidence': avg_confidence
        }


class MetaLearningService:
    """元学习服务类"""
    
    def __init__(self):
        self.db = BaseMySql()
        self.maml_learners = {}
        self.prototypical_networks = {}
        
        # 元学习配置
        self.meta_config = {
            'inner_lr': 0.01,
            'meta_lr': 0.001,
            'inner_steps': 5,
            'support_size': 5,
            'query_size': 15
        }
        
        # 任务类型
        self.task_types = {
            'social_interaction': '社交互动',
            'content_generation': '内容生成',
            'emotion_recognition': '情感识别',
            'decision_making': '决策制定'
        }
    
    def get_maml_learner(self, robot_id: int, 
                         model: Optional[nn.Module] = None) -> MAML:
        """获取或创建MAML学习器"""
        if robot_id not in self.maml_learners:
            if model is None:
                model = self._create_meta_model()
            
            maml = MAML(
                model=model,
                inner_lr=self.meta_config['inner_lr'],
                meta_lr=self.meta_config['meta_lr'],
                inner_steps=self.meta_config['inner_steps']
            )
            
            self.maml_learners[robot_id] = maml
        
        return self.maml_learners[robot_id]
    
    def _create_meta_model(self) -> nn.Module:
        """创建元学习模型"""
        if not PYTORCH_AVAILABLE:
            return None
        
        class MetaModel(nn.Module):
            def __init__(self):
                super(MetaModel, self).__init__()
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
        
        return MetaModel()
    
    def create_meta_task(self, task_id: str, task_type: str,
                         data: List[Dict[str, Any]]) -> MetaTask:
        """创建元任务"""
        # 编码数据
        encoded_data = [self._encode_task_data(d) for d in data]
        
        # 分割支持集和查询集
        support_size = min(self.meta_config['support_size'], len(encoded_data))
        support_set = encoded_data[:support_size]
        query_set = encoded_data[support_size:]
        
        task = MetaTask(
            task_id=task_id,
            support_set=support_set,
            query_set=query_set,
            task_type=task_type
        )
        
        task.metadata = {
            'created_at': datetime.now().isoformat(),
            'data_size': len(data),
            'support_size': support_size,
            'query_size': len(query_set)
        }
        
        return task
    
    def _encode_task_data(self, data: Dict[str, Any]) -> Tuple[np.ndarray, int]:
        """编码任务数据"""
        # 简化的编码
        features = np.zeros(128)
        
        # 任务类型编码
        task_type = data.get('type', 'unknown')
        type_mapping = {
            'social': [1, 0, 0, 0],
            'content': [0, 1, 0, 0],
            'emotion': [0, 0, 1, 0],
            'decision': [0, 0, 0, 1]
        }
        features[:4] = type_mapping.get(task_type, [0, 0, 0, 0])
        
        # 情感编码
        emotion = data.get('emotion', 'neutral')
        emotion_mapping = {
            'happy': [1, 0, 0, 0, 0],
            'sad': [0, 1, 0, 0, 0],
            'angry': [0, 0, 1, 0, 0],
            'fear': [0, 0, 0, 1, 0],
            'neutral': [0, 0, 0, 0, 1]
        }
        features[4:9] = emotion_mapping.get(emotion, [0, 0, 0, 0, 1])
        
        # 时间特征
        timestamp = data.get('timestamp', datetime.now())
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp)
        features[9] = timestamp.hour / 24.0
        features[10] = timestamp.weekday() / 7.0
        
        # 内容长度
        content = data.get('content', '')
        features[11] = min(len(content) / 500.0, 1.0)
        
        # 目标标签（简化）
        target = data.get('target', 0)
        
        return features, target
    
    def meta_train(self, robot_id: int, tasks: List[MetaTask],
                   epochs: int = 10) -> Dict[str, Any]:
        """元训练"""
        maml = self.get_maml_learner(robot_id)
        
        epoch_results = []
        
        for epoch in range(epochs):
            # 随机打乱任务
            np.random.shuffle(tasks)
            
            # 元更新
            result = maml.meta_update(tasks)
            result['epoch'] = epoch
            epoch_results.append(result)
        
        # 计算平均损失
        avg_loss = np.mean([r['meta_loss'] for r in epoch_results])
        
        return {
            'success': True,
            'epochs': epochs,
            'num_tasks': len(tasks),
            'avg_meta_loss': avg_loss,
            'epoch_results': epoch_results
        }
    
    def fast_adapt(self, robot_id: int, task: MetaTask,
                   adaptation_steps: Optional[int] = None) -> Dict[str, Any]:
        """快速适应新任务"""
        maml = self.get_maml_learner(robot_id)
        
        # 适应任务
        adapted_model, adaptation_result = maml.adapt_to_task(task, adaptation_steps)
        
        return {
            'success': True,
            'adaptation_result': adaptation_result,
            'task_id': task.task_id,
            'task_type': task.task_type
        }
    
    def few_shot_learning(self, robot_id: int, task_type: str,
                          examples: List[Dict[str, Any]],
                          num_shots: int = 5) -> Dict[str, Any]:
        """少样本学习"""
        # 创建任务
        task_id = f"{task_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        task = self.create_meta_task(task_id, task_type, examples)
        
        # 快速适应
        adaptation_result = self.fast_adapt(robot_id, task)
        
        return {
            'success': True,
            'task_type': task_type,
            'num_shots': num_shots,
            'adaptation_result': adaptation_result
        }
    
    def get_prototypical_network(self, robot_id: int) -> PrototypicalNetworks:
        """获取原型网络"""
        if robot_id not in self.prototypical_networks:
            self.prototypical_networks[robot_id] = PrototypicalNetworks()
        return self.prototypical_networks[robot_id]
    
    def prototype_based_classification(self, robot_id: int,
                                      support_set: List[Dict[str, Any]],
                                      query: Dict[str, Any]) -> Dict[str, Any]:
        """基于原型的分类"""
        proto_net = self.get_prototypical_network(robot_id)
        
        # 编码支持集
        encoded_support = [(self._encode_task_data(d)[0], self._encode_task_data(d)[1]) 
                          for d in support_set]
        
        # 计算原型
        prototypes = proto_net.compute_prototypes(encoded_support)
        
        # 编码查询
        encoded_query = self._encode_task_data(query)[0]
        
        # 分类
        predicted_class, confidence = proto_net.classify(encoded_query, prototypes)
        
        return {
            'predicted_class': predicted_class,
            'confidence': confidence,
            'num_classes': len(prototypes)
        }
    
    def evaluate_meta_learning(self, robot_id: int,
                               test_tasks: List[MetaTask]) -> Dict[str, Any]:
        """评估元学习"""
        maml = self.get_maml_learner(robot_id)
        
        results = []
        
        for task in test_tasks:
            # 快速适应
            _, adaptation_result = maml.adapt_to_task(task)
            results.append(adaptation_result)
        
        # 计算统计
        accuracies = [r['accuracy'] for r in results]
        avg_accuracy = np.mean(accuracies) if accuracies else 0.0
        
        return {
            'num_test_tasks': len(test_tasks),
            'avg_accuracy': avg_accuracy,
            'min_accuracy': np.min(accuracies) if accuracies else 0.0,
            'max_accuracy': np.max(accuracies) if accuracies else 0.0,
            'std_accuracy': np.std(accuracies) if accuracies else 0.0,
            'results': results
        }
    
    def get_meta_learning_capabilities(self) -> Dict[str, Any]:
        """获取元学习能力"""
        return {
            'model_agnostic_meta_learning': True,
            'fast_adaptation': True,
            'few_shot_learning': True,
            'prototypical_networks': True,
            'cross_task_generalization': True,
            'meta_optimization': True,
            'task_types': list(self.task_types.keys()),
            'current_config': self.meta_config.copy()
        }
    
    def update_meta_config(self, config_updates: Dict[str, Any]) -> Dict[str, Any]:
        """更新元学习配置"""
        for key, value in config_updates.items():
            if key in self.meta_config:
                self.meta_config[key] = value
        
        return {
            'success': True,
            'updated_config': self.meta_config.copy()
        }
    
    def get_meta_learning_statistics(self, robot_id: int) -> Dict[str, Any]:
        """获取元学习统计"""
        stats = {
            'robot_id': robot_id,
            'config': self.meta_config.copy()
        }
        
        if robot_id in self.maml_learners:
            maml = self.maml_learners[robot_id]
            stats['maml_stats'] = maml.get_meta_statistics()
        
        return stats