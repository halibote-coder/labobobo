"""
深度Q网络（DQN）强化学习服务
让机器人能够通过强化学习优化社交互动策略
支持经验回放、目标网络、探索-利用平衡
"""

import random
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Any, Tuple, Optional
from collections import deque
from config.database import BaseMySql

try:
    import torch
    import torch.nn as nn
    import torch.optim as optim
    from torch.nn.functional import mse_loss
    PYTORCH_AVAILABLE = True
    
    class DQNNetwork(nn.Module):
        """DQN神经网络"""
        
        def __init__(self, state_size: int, action_size: int, hidden_size: int = 128):
            super(DQNNetwork, self).__init__()
            
            self.fc1 = nn.Linear(state_size, hidden_size)
            self.fc2 = nn.Linear(hidden_size, hidden_size)
            self.fc3 = nn.Linear(hidden_size, hidden_size // 2)
            self.fc4 = nn.Linear(hidden_size // 2, action_size)
            
            self.dropout = nn.Dropout(0.2)
            self.relu = nn.ReLU()
        
        def forward(self, x):
            x = self.relu(self.fc1(x))
            x = self.dropout(x)
            x = self.relu(self.fc2(x))
            x = self.dropout(x)
            x = self.relu(self.fc3(x))
            x = self.fc4(x)
            return x
except ImportError:
    PYTORCH_AVAILABLE = False
    print("[警告] PyTorch未安装，DQN功能将使用简化版本")


class ReplayBuffer:
    """经验回放缓冲区"""
    
    def __init__(self, capacity: int = 10000):
        self.capacity = capacity
        self.buffer = deque(maxlen=capacity)
    
    def push(self, state: np.ndarray, action: int, reward: float, 
             next_state: np.ndarray, done: bool):
        """添加经验"""
        self.buffer.append((state, action, reward, next_state, done))
    
    def sample(self, batch_size: int) -> List[Tuple]:
        """采样经验"""
        return random.sample(self.buffer, batch_size)
    
    def __len__(self) -> int:
        return len(self.buffer)


class DQNAgent:
    """DQN智能体"""
    
    def __init__(self, state_size: int, action_size: int, 
                 learning_rate: float = 0.001, gamma: float = 0.95,
                 epsilon: float = 1.0, epsilon_decay: float = 0.995,
                 epsilon_min: float = 0.01, batch_size: int = 32,
                 memory_size: int = 10000):
        
        self.state_size = state_size
        self.action_size = action_size
        self.learning_rate = learning_rate
        self.gamma = gamma
        self.epsilon = epsilon
        self.epsilon_decay = epsilon_decay
        self.epsilon_min = epsilon_min
        self.batch_size = batch_size
        
        # 神经网络
        self.device = 'cpu'
        
        if PYTORCH_AVAILABLE:
            self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
            self.policy_net = DQNNetwork(state_size, action_size).to(self.device)
            self.target_net = DQNNetwork(state_size, action_size).to(self.device)
            self.optimizer = optim.Adam(self.policy_net.parameters(), lr=learning_rate)
            self.update_target_network()
            
            # 经验回放
            self.memory = ReplayBuffer(memory_size)
        else:
            self.policy_net = None
            self.target_net = None
            self.optimizer = None
            self.memory = None
    
    def update_target_network(self):
        """更新目标网络"""
        if self.target_net and self.policy_net:
            self.target_net.load_state_dict(self.policy_net.state_dict())
    
    def get_state(self, robot_id: int, context: Dict[str, Any]) -> np.ndarray:
        """获取状态表示"""
        state = []
        
        # 情感状态
        emotional_state = context.get('emotional_state', 'neutral')
        emotion_encoding = {
            'neutral': 0.5, 'happy': 0.8, 'sad': 0.2, 'excited': 0.9,
            'calm': 0.6, 'anxious': 0.3, 'angry': 0.1, 'confident': 0.85
        }
        state.append(emotion_encoding.get(emotional_state, 0.5))
        
        # 今日互动次数
        interactions = context.get('today_interactions', 0)
        state.append(min(1.0, interactions / 20.0))
        
        # 时间特征
        hour = datetime.now().hour
        state.append(hour / 24.0)
        
        # 星期特征
        weekday = datetime.now().weekday()
        state.append(weekday / 7.0)
        
        # 关系状态
        affinity = context.get('target_affinity', 50)
        state.append(affinity / 100.0)
        
        # 能量水平
        energy = context.get('energy_level', 0.5)
        state.append(energy)
        
        # 学习进度
        proficiency = context.get('proficiency', 0.5)
        state.append(proficiency)
        
        # 社交频率
        social_freq = context.get('social_frequency', 0.5)
        state.append(social_freq)
        
        return np.array(state, dtype=np.float32)
    
    def select_action(self, state: np.ndarray, training: bool = True) -> int:
        """选择动作"""
        if training and random.random() < self.epsilon:
            return random.randrange(self.action_size)
        
        if self.policy_net:
            with torch.no_grad():
                state_tensor = torch.FloatTensor(state).unsqueeze(0).to(self.device)
                q_values = self.policy_net(state_tensor)
                return q_values.argmax().item()
        else:
            return random.randrange(self.action_size)
    
    def train_step(self):
        """训练一步"""
        if not PYTORCH_AVAILABLE or len(self.memory) < self.batch_size:
            return
        
        # 采样经验
        batch = self.memory.sample(self.batch_size)
        states = torch.FloatTensor([e[0] for e in batch]).to(self.device)
        actions = torch.LongTensor([e[1] for e in batch]).to(self.device)
        rewards = torch.FloatTensor([e[2] for e in batch]).to(self.device)
        next_states = torch.FloatTensor([e[3] for e in batch]).to(self.device)
        dones = torch.FloatTensor([e[4] for e in batch]).to(self.device)
        
        # 计算Q值
        current_q_values = self.policy_net(states).gather(1, actions.unsqueeze(1))
        
        # 计算目标Q值
        with torch.no_grad():
            next_q_values = self.target_net(next_states).max(1)[0]
            target_q_values = rewards + (1 - dones) * self.gamma * next_q_values
        
        # 计算损失
        loss = mse_loss(current_q_values.squeeze(), target_q_values)
        
        # 优化
        self.optimizer.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(self.policy_net.parameters(), 1.0)
        self.optimizer.step()
        
        # 衰减epsilon
        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay
    
    def save_model(self, path: str):
        """保存模型"""
        if self.policy_net:
            torch.save({
                'policy_net_state_dict': self.policy_net.state_dict(),
                'target_net_state_dict': self.target_net.state_dict(),
                'optimizer_state_dict': self.optimizer.state_dict(),
                'epsilon': self.epsilon
            }, path)
    
    def load_model(self, path: str):
        """加载模型"""
        if self.policy_net:
            checkpoint = torch.load(path)
            self.policy_net.load_state_dict(checkpoint['policy_net_state_dict'])
            self.target_net.load_state_dict(checkpoint['target_net_state_dict'])
            self.optimizer.load_state_dict(checkpoint['optimizer_state_dict'])
            self.epsilon = checkpoint['epsilon']


class DQNService:
    """DQN服务类"""
    
    def __init__(self):
        self.db = BaseMySql()
        self.agents = {}
        
        # 动作空间
        self.actions = ['post', 'comment', 'like', 'follow', 'wait']
        self.action_size = len(self.actions)
        
        # 状态大小（根据get_state方法确定）
        self.state_size = 8
        
        # 奖励函数权重
        self.reward_weights = {
            'engagement': 0.4,      # 互动质量
            'relationship': 0.3,     # 关系改善
            'learning': 0.2,         # 学习进步
            'energy': 0.1           # 能量管理
        }
    
    def get_agent(self, robot_id: int) -> DQNAgent:
        """获取或创建智能体"""
        if robot_id not in self.agents:
            self.agents[robot_id] = DQNAgent(
                state_size=self.state_size,
                action_size=self.action_size
            )
        return self.agents[robot_id]
    
    def make_decision(self, robot_id: int, context: Dict[str, Any], 
                     training: bool = True) -> Dict[str, Any]:
        """使用DQN做出决策"""
        agent = self.get_agent(robot_id)
        
        # 获取状态
        state = agent.get_state(robot_id, context)
        
        # 选择动作
        action_idx = agent.select_action(state, training=training)
        action = self.actions[action_idx]
        
        # 计算置信度
        if agent.policy_net:
            with torch.no_grad():
                state_tensor = torch.FloatTensor(state).unsqueeze(0).to(agent.device)
                q_values = agent.policy_net(state_tensor)
                confidence = float(torch.softmax(q_values, dim=1)[0][action_idx])
        else:
            confidence = 0.5
        
        return {
            'action': action,
            'action_index': action_idx,
            'confidence': confidence,
            'epsilon': agent.epsilon,
            'state': state.tolist()
        }
    
    def update_agent(self, robot_id: int, context: Dict[str, Any], 
                    action: str, reward: float, next_context: Dict[str, Any], 
                    done: bool = False):
        """更新智能体"""
        agent = self.get_agent(robot_id)
        
        # 获取状态
        state = agent.get_state(robot_id, context)
        next_state = agent.get_state(robot_id, next_context)
        
        # 获取动作索引
        action_idx = self.actions.index(action) if action in self.actions else 0
        
        # 存储经验
        if agent.memory:
            agent.memory.push(state, action_idx, reward, next_state, done)
        
        # 训练
        agent.train_step()
    
    def calculate_reward(self, robot_id: int, action: str, 
                       result: Dict[str, Any]) -> float:
        """计算奖励"""
        reward = 0.0
        
        # 互动质量奖励
        engagement_score = result.get('engagement_score', 0)
        reward += engagement_score * self.reward_weights['engagement']
        
        # 关系改善奖励
        relationship_delta = result.get('relationship_delta', 0)
        reward += relationship_delta * self.reward_weights['relationship']
        
        # 学习进步奖励
        learning_delta = result.get('learning_delta', 0)
        reward += learning_delta * self.reward_weights['learning']
        
        # 能量管理奖励
        energy_cost = result.get('energy_cost', 0)
        reward -= energy_cost * self.reward_weights['energy']
        
        # 归一化到[-1, 1]范围
        reward = max(-1.0, min(1.0, reward))
        
        return reward
    
    def train_episode(self, robot_id: int, max_steps: int = 100) -> Dict[str, Any]:
        """训练一个episode"""
        agent = self.get_agent(robot_id)
        
        total_reward = 0.0
        steps = 0
        
        for step in range(max_steps):
            # 获取上下文
            context = self._get_context(robot_id)
            
            # 做出决策
            decision = self.make_decision(robot_id, context, training=True)
            action = decision['action']
            
            # 执行动作并获取结果
            result = self._execute_action(robot_id, action, context)
            
            # 计算奖励
            reward = self.calculate_reward(robot_id, action, result)
            total_reward += reward
            
            # 获取下一个上下文
            next_context = self._get_next_context(robot_id, context, action, result)
            
            # 更新智能体
            done = step == max_steps - 1
            self.update_agent(robot_id, context, action, reward, next_context, done)
            
            steps += 1
            
            if done:
                break
        
        # 定期更新目标网络
        if steps % 10 == 0:
            agent.update_target_network()
        
        return {
            'total_reward': total_reward,
            'steps': steps,
            'epsilon': agent.epsilon
        }
    
    def _get_context(self, robot_id: int) -> Dict[str, Any]:
        """获取上下文"""
        # 获取机器人配置
        robot_config = self.db.select_one(
            'robot_users_config',
            where='robot_id = %s',
            where_params=(robot_id,)
        )
        
        # 获取今日统计
        today = datetime.now().date()
        daily_stats = self.db.select_one(
            'robot_daily_stats',
            where='robot_id = %s AND stat_date = %s',
            where_params=(robot_id, today)
        )
        
        # 构建上下文
        context = {
            'emotional_state': robot_config.get('emotional_state', 'neutral') if robot_config else 'neutral',
            'today_interactions': (
                daily_stats['posts_count'] + daily_stats['likes_count'] + 
                daily_stats['comments_count'] + daily_stats['follows_count']
            ) if daily_stats else 0,
            'target_affinity': 50,  # 默认值
            'energy_level': 0.7,
            'proficiency': 0.6,
            'social_frequency': 0.5
        }
        
        return context
    
    def _get_next_context(self, robot_id: int, context: Dict[str, Any], 
                         action: str, result: Dict[str, Any]) -> Dict[str, Any]:
        """获取下一个上下文"""
        next_context = context.copy()
        
        # 更新互动次数
        next_context['today_interactions'] += 1
        
        # 更新能量水平
        energy_cost = result.get('energy_cost', 0.1)
        next_context['energy_level'] = max(0.0, next_context['energy_level'] - energy_cost)
        
        # 更新熟练度
        learning_delta = result.get('learning_delta', 0.01)
        next_context['proficiency'] = min(1.0, next_context['proficiency'] + learning_delta)
        
        # 更新关系
        relationship_delta = result.get('relationship_delta', 0)
        next_context['target_affinity'] = max(0, min(100, 
            next_context['target_affinity'] + relationship_delta))
        
        return next_context
    
    def _execute_action(self, robot_id: int, action: str, 
                       context: Dict[str, Any]) -> Dict[str, Any]:
        """执行动作（模拟）"""
        # 这里应该是实际执行动作的逻辑
        # 现在返回模拟结果
        
        import random
        
        result = {
            'engagement_score': random.uniform(0, 1),
            'relationship_delta': random.uniform(-0.1, 0.1),
            'learning_delta': random.uniform(0, 0.05),
            'energy_cost': random.uniform(0.05, 0.2)
        }
        
        return result
    
    def save_agent_model(self, robot_id: int, path: str):
        """保存智能体模型"""
        if robot_id in self.agents:
            self.agents[robot_id].save_model(path)
    
    def load_agent_model(self, robot_id: int, path: str):
        """加载智能体模型"""
        agent = self.get_agent(robot_id)
        agent.load_model(path)
    
    def get_training_stats(self, robot_id: int) -> Dict[str, Any]:
        """获取训练统计"""
        if robot_id not in self.agents:
            return {}
        
        agent = self.agents[robot_id]
        
        stats = {
            'epsilon': agent.epsilon,
            'memory_size': len(agent.memory) if agent.memory else 0,
            'device': agent.device,
            'pytorch_available': PYTORCH_AVAILABLE
        }
        
        return stats
    
    def evaluate_policy(self, robot_id: int, num_episodes: int = 10) -> Dict[str, Any]:
        """评估策略"""
        total_rewards = []
        
        for episode in range(num_episodes):
            context = self._get_context(robot_id)
            episode_reward = 0.0
            steps = 0
            
            for step in range(100):
                decision = self.make_decision(robot_id, context, training=False)
                action = decision['action']
                
                result = self._execute_action(robot_id, action, context)
                reward = self.calculate_reward(robot_id, action, result)
                episode_reward += reward
                
                context = self._get_next_context(robot_id, context, action, result)
                steps += 1
            
            total_rewards.append(episode_reward)
        
        return {
            'average_reward': np.mean(total_rewards),
            'std_reward': np.std(total_rewards),
            'min_reward': np.min(total_rewards),
            'max_reward': np.max(total_rewards),
            'num_episodes': num_episodes
        }