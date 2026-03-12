"""
情感计算模型服务
使用V-A-D（效价-唤醒度-支配度）三维情感模型
支持情感状态空间建模、情感转移、情感传染机制
"""

import numpy as np
import json
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from config.database import BaseMySql

try:
    from sklearn.cluster import KMeans
    from sklearn.preprocessing import StandardScaler
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("[警告] scikit-learn未安装，情感计算功能将使用简化版本")


class VADModel:
    """V-A-D情感模型"""
    
    def __init__(self):
        # V-A-D维度定义
        # V (Valence): 效价，从负（消极）到正（积极），范围[-1, 1]
        # A (Arousal): 唤醒度，从平静到激动，范围[0, 1]
        # D (Dominance): 支配度，从顺从到支配，范围[0, 1]
        
        # 基础情感状态
        self.basic_emotions = {
            'happy': {'V': 0.8, 'A': 0.7, 'D': 0.6},
            'sad': {'V': -0.6, 'A': 0.3, 'D': 0.2},
            'angry': {'V': -0.5, 'A': 0.8, 'D': 0.7},
            'fear': {'V': -0.7, 'A': 0.7, 'D': 0.1},
            'disgust': {'V': -0.6, 'A': 0.5, 'D': 0.3},
            'surprise': {'V': 0.4, 'A': 0.8, 'D': 0.3},
            'neutral': {'V': 0.0, 'A': 0.3, 'D': 0.5},
            'excited': {'V': 0.9, 'A': 0.9, 'D': 0.7},
            'calm': {'V': 0.3, 'A': 0.2, 'D': 0.6},
            'anxious': {'V': -0.3, 'A': 0.8, 'D': 0.2},
            'confident': {'V': 0.7, 'A': 0.5, 'D': 0.8},
            'nostalgic': {'V': 0.1, 'A': 0.4, 'D': 0.4},
            'grateful': {'V': 0.8, 'A': 0.4, 'D': 0.5},
            'encouraging': {'V': 0.7, 'A': 0.5, 'D': 0.6},
            'tired': {'V': -0.2, 'A': 0.2, 'D': 0.3}
        }
        
        # 情感转移概率矩阵
        self.transition_matrix = self._build_transition_matrix()
        
        # 情感词库
        self.emotion_lexicon = self._build_emotion_lexicon()
        
        if SKLEARN_AVAILABLE:
            self.scaler = StandardScaler()
            self.kmeans = None
    
    def _build_transition_matrix(self) -> Dict[str, Dict[str, float]]:
        """构建情感转移概率矩阵"""
        # 简化的转移矩阵
        transitions = {
            'happy': {
                'happy': 0.6, 'excited': 0.2, 'calm': 0.1, 'neutral': 0.1
            },
            'sad': {
                'sad': 0.5, 'neutral': 0.2, 'calm': 0.2, 'anxious': 0.1
            },
            'angry': {
                'angry': 0.4, 'anxious': 0.3, 'neutral': 0.2, 'sad': 0.1
            },
            'fear': {
                'fear': 0.4, 'anxious': 0.3, 'sad': 0.2, 'neutral': 0.1
            },
            'surprise': {
                'surprise': 0.3, 'excited': 0.3, 'happy': 0.2, 'neutral': 0.2
            },
            'neutral': {
                'neutral': 0.4, 'happy': 0.2, 'calm': 0.2, 'sad': 0.2
            },
            'excited': {
                'excited': 0.5, 'happy': 0.3, 'surprise': 0.1, 'neutral': 0.1
            },
            'calm': {
                'calm': 0.5, 'neutral': 0.3, 'happy': 0.1, 'sad': 0.1
            },
            'anxious': {
                'anxious': 0.4, 'fear': 0.2, 'sad': 0.2, 'neutral': 0.2
            },
            'confident': {
                'confident': 0.5, 'happy': 0.2, 'excited': 0.2, 'calm': 0.1
            },
            'nostalgic': {
                'nostalgic': 0.4, 'sad': 0.2, 'calm': 0.2, 'neutral': 0.2
            },
            'grateful': {
                'grateful': 0.5, 'happy': 0.3, 'calm': 0.1, 'neutral': 0.1
            },
            'encouraging': {
                'encouraging': 0.5, 'confident': 0.2, 'happy': 0.2, 'calm': 0.1
            },
            'tired': {
                'tired': 0.4, 'sad': 0.2, 'calm': 0.2, 'neutral': 0.2
            }
        }
        
        # 确保概率和为1
        for emotion in transitions:
            total = sum(transitions[emotion].values())
            for next_emotion in transitions[emotion]:
                transitions[emotion][next_emotion] /= total
        
        return transitions
    
    def _build_emotion_lexicon(self) -> Dict[str, Dict[str, float]]:
        """构建情感词库"""
        lexicon = {
            'happy': ['开心', '快乐', '高兴', '幸福', '喜悦', '愉快', '欢乐', '欣喜'],
            'sad': ['难过', '悲伤', '伤心', '痛苦', '忧郁', '哀愁', '悲痛', '哀伤'],
            'angry': ['生气', '愤怒', '恼火', '气愤', '恼怒', '暴怒', '发火', '怒气'],
            'fear': ['害怕', '恐惧', '担心', '担忧', '忧虑', '惊恐', '恐慌', '畏惧'],
            'disgust': ['厌恶', '讨厌', '恶心', '反感', '憎恨', '鄙视', '嫌弃', '反感'],
            'surprise': ['惊讶', '惊奇', '意外', '震惊', '吃惊', '诧异', '惊愕', '惊异'],
            'neutral': ['平静', '淡然', '平常', '一般', '普通', '正常', '平淡', '寻常'],
            'excited': ['兴奋', '激动', '振奋', '热情', '狂喜', '激动人心', '热血', '激情'],
            'calm': ['平静', '安宁', '宁静', '安详', '恬静', '从容', '淡定', '镇定'],
            'anxious': ['焦虑', '紧张', '不安', '焦躁', '烦躁', '忧虑', '担忧', '心慌'],
            'confident': ['自信', '信心', '确信', '肯定', '有把握', '坚信', '笃定', '自信满满'],
            'nostalgic': ['怀念', '想念', '回忆', '眷恋', '怀念过去', '怀旧', '追忆', '缅怀'],
            'grateful': ['感激', '感谢', '感恩', '谢谢', '多谢', '感谢不尽', '感恩戴德', '感激涕零'],
            'encouraging': ['鼓励', '激励', '鼓舞', '支持', '加油', '支持', '勉励', '激励人心'],
            'tired': ['疲惫', '疲倦', '累', '疲劳', '劳累', '困倦', '乏力', '精疲力竭']
        }
        
        # 为每个词分配权重
        weighted_lexicon = {}
        for emotion, words in lexicon.items():
            weighted_lexicon[emotion] = {}
            for i, word in enumerate(words):
                weight = 1.0 - (i * 0.1)
                weighted_lexicon[emotion][word] = max(0.1, weight)
        
        return weighted_lexicon
    
    def text_to_vad(self, text: str) -> Dict[str, float]:
        """将文本转换为V-A-D值"""
        v_scores = []
        a_scores = []
        d_scores = []
        
        for emotion, words in self.emotion_lexicon.items():
            for word, weight in words.items():
                if word in text:
                    vad = self.basic_emotions[emotion]
                    v_scores.append(vad['V'] * weight)
                    a_scores.append(vad['A'] * weight)
                    d_scores.append(vad['D'] * weight)
        
        if v_scores:
            v = np.mean(v_scores)
            a = np.mean(a_scores)
            d = np.mean(d_scores)
        else:
            v, a, d = 0.0, 0.3, 0.5
        
        return {'V': v, 'A': a, 'D': d}
    
    def vad_to_emotion(self, vad: Dict[str, float]) -> str:
        """将V-A-D值转换为情感标签"""
        best_emotion = 'neutral'
        best_distance = float('inf')
        
        for emotion, emotion_vad in self.basic_emotions.items():
            distance = np.sqrt(
                (vad['V'] - emotion_vad['V'])**2 +
                (vad['A'] - emotion_vad['A'])**2 +
                (vad['D'] - emotion_vad['D'])**2
            )
            
            if distance < best_distance:
                best_distance = distance
                best_emotion = emotion
        
        return best_emotion
    
    def transition_emotion(self, current_emotion: str, stimulus: str = 'neutral') -> str:
        """情感转移"""
        if current_emotion not in self.transition_matrix:
            return 'neutral'
        
        transitions = self.transition_matrix[current_emotion]
        
        # 根据刺激调整转移概率
        adjusted_transitions = self._adjust_transitions(transitions, stimulus)
        
        # 随机选择下一个情感
        emotions = list(adjusted_transitions.keys())
        probabilities = list(adjusted_transitions.values())
        
        next_emotion = np.random.choice(emotions, p=probabilities)
        
        return next_emotion
    
    def _adjust_transitions(self, transitions: Dict[str, float], 
                           stimulus: str) -> Dict[str, float]:
        """根据刺激调整转移概率"""
        adjusted = transitions.copy()
        
        # 分析刺激的情感
        stimulus_vad = self.text_to_vad(stimulus)
        stimulus_emotion = self.vad_to_emotion(stimulus_vad)
        
        # 增加向刺激情感的转移概率
        if stimulus_emotion in adjusted:
            adjusted[stimulus_emotion] *= 1.5
        
        # 重新归一化
        total = sum(adjusted.values())
        for emotion in adjusted:
            adjusted[emotion] /= total
        
        return adjusted
    
    def emotional_contagion(self, source_emotion: str, 
                            target_emotion: str, 
                            intimacy: float = 0.5) -> str:
        """情感传染"""
        # 传染强度基于亲密程度
        contagion_strength = intimacy * 0.3
        
        # 计算传染后的情感
        source_vad = self.basic_emotions[source_emotion]
        target_vad = self.basic_emotions[target_emotion]
        
        new_vad = {
            'V': target_vad['V'] + (source_vad['V'] - target_vad['V']) * contagion_strength,
            'A': target_vad['A'] + (source_vad['A'] - target_vad['A']) * contagion_strength,
            'D': target_vad['D'] + (source_vad['D'] - target_vad['D']) * contagion_strength
        }
        
        # 确保在合理范围内
        new_vad['V'] = max(-1.0, min(1.0, new_vad['V']))
        new_vad['A'] = max(0.0, min(1.0, new_vad['A']))
        new_vad['D'] = max(0.0, min(1.0, new_vad['D']))
        
        return self.vad_to_emotion(new_vad)
    
    def emotion_similarity(self, emotion1: str, emotion2: str) -> float:
        """计算情感相似度"""
        vad1 = self.basic_emotions.get(emotion1, self.basic_emotions['neutral'])
        vad2 = self.basic_emotions.get(emotion2, self.basic_emotions['neutral'])
        
        distance = np.sqrt(
            (vad1['V'] - vad2['V'])**2 +
            (vad1['A'] - vad2['A'])**2 +
            (vad1['D'] - vad2['D'])**2
        )
        
        # 转换为相似度（距离越小，相似度越高）
        max_distance = np.sqrt(4 + 1 + 1)  # 最大可能距离
        similarity = 1.0 - (distance / max_distance)
        
        return max(0.0, similarity)
    
    def cluster_emotions(self, emotion_history: List[str], n_clusters: int = 3) -> Dict[str, Any]:
        """情感聚类分析"""
        if not SKLEARN_AVAILABLE or len(emotion_history) < n_clusters:
            return self._simple_cluster(emotion_history, n_clusters)
        
        # 将情感转换为V-A-D向量
        vectors = []
        for emotion in emotion_history:
            vad = self.basic_emotions.get(emotion, self.basic_emotions['neutral'])
            vectors.append([vad['V'], vad['A'], vad['D']])
        
        vectors = np.array(vectors)
        
        # 标准化
        vectors_scaled = self.scaler.fit_transform(vectors)
        
        # 聚类
        kmeans = KMeans(n_clusters=n_clusters, random_state=42)
        labels = kmeans.fit_predict(vectors_scaled)
        
        # 分析聚类结果
        clusters = {}
        for i in range(n_clusters):
            cluster_emotions = [emotion_history[j] for j in range(len(emotion_history)) if labels[j] == i]
            cluster_center = kmeans.cluster_centers_[i]
            
            # 找到最近的情感标签
            center_vad = {
                'V': cluster_center[0],
                'A': cluster_center[1],
                'D': cluster_center[2]
            }
            representative_emotion = self.vad_to_emotion(center_vad)
            
            clusters[f'cluster_{i}'] = {
                'emotions': cluster_emotions,
                'count': len(cluster_emotions),
                'representative_emotion': representative_emotion,
                'center': center_vad
            }
        
        return clusters
    
    def _simple_cluster(self, emotion_history: List[str], n_clusters: int) -> Dict[str, Any]:
        """简化的聚类（降级方案）"""
        # 统计情感出现频率
        emotion_counts = {}
        for emotion in emotion_history:
            emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
        
        # 按频率排序
        sorted_emotions = sorted(emotion_counts.items(), key=lambda x: x[1], reverse=True)
        
        # 创建聚类
        clusters = {}
        for i in range(min(n_clusters, len(sorted_emotions))):
            emotion, count = sorted_emotions[i]
            clusters[f'cluster_{i}'] = {
                'emotions': [emotion],
                'count': count,
                'representative_emotion': emotion,
                'center': self.basic_emotions.get(emotion, self.basic_emotions['neutral'])
            }
        
        return clusters
    
    def predict_emotion_trend(self, emotion_history: List[str], 
                              steps: int = 5) -> List[str]:
        """预测情感趋势"""
        if not emotion_history:
            return ['neutral'] * steps
        
        current_emotion = emotion_history[-1]
        trend = [current_emotion]
        
        for _ in range(steps):
            next_emotion = self.transition_emotion(current_emotion)
            trend.append(next_emotion)
            current_emotion = next_emotion
        
        return trend
    
    def get_emotion_intensity(self, emotion: str) -> float:
        """获取情感强度"""
        vad = self.basic_emotions.get(emotion, self.basic_emotions['neutral'])
        
        # 计算强度（使用V-A-D的模）
        intensity = np.sqrt(vad['V']**2 + vad['A']**2 + vad['D']**2)
        
        return intensity


class EmotionComputationService:
    """情感计算服务类"""
    
    def __init__(self):
        self.db = BaseMySql()
        self.vad_model = VADModel()
        
        # 情感记忆衰减参数
        self.decay_rate = 0.95
        self.decay_interval = timedelta(hours=1)
    
    def analyze_emotion(self, text: str) -> Dict[str, Any]:
        """分析文本情感"""
        # 获取V-A-D值
        vad = self.vad_model.text_to_vad(text)
        
        # 转换为情感标签
        emotion = self.vad_model.vad_to_emotion(vad)
        
        # 获取情感强度
        intensity = self.vad_model.get_emotion_intensity(emotion)
        
        return {
            'emotion': emotion,
            'vad': vad,
            'intensity': intensity,
            'confidence': min(1.0, intensity / 1.5)
        }
    
    def update_robot_emotion(self, robot_id: int, stimulus: str) -> Dict[str, Any]:
        """更新机器人情感状态"""
        # 获取当前情感状态
        robot_config = self.db.select_one(
            'robot_users_config',
            where='robot_id = %s',
            where_params=(robot_id,)
        )
        
        if not robot_config:
            return {'error': '机器人不存在'}
        
        current_emotion = robot_config.get('emotional_state', 'neutral')
        
        # 情感转移
        new_emotion = self.vad_model.transition_emotion(current_emotion, stimulus)
        
        # 更新数据库
        self.db.update(
            'robot_users_config',
            {'emotional_state': new_emotion},
            where='robot_id = %s',
            where_params=(robot_id,)
        )
        
        # 记录情感变化
        self._record_emotion_change(robot_id, current_emotion, new_emotion, stimulus)
        
        return {
            'previous_emotion': current_emotion,
            'new_emotion': new_emotion,
            'stimulus': stimulus,
            'vad': self.vad_model.basic_emotions.get(new_emotion, {})
        }
    
    def _record_emotion_change(self, robot_id: int, old_emotion: str, 
                               new_emotion: str, stimulus: str):
        """记录情感变化"""
        try:
            from modules.shared.robot_users.robot_learning_service import RobotLearningService
            learning_service = RobotLearningService()
            
            content = f"情感从{old_emotion}变为{new_emotion}，刺激：{stimulus}"
            
            learning_service.add_learning(
                robot_id=robot_id,
                learning_type='emotion_change',
                content=content,
                source_type='emotion_computation',
                emotion=new_emotion,
                importance=6
            )
        except Exception as e:
            print(f"[情感计算] 记录情感变化失败: {str(e)}")
    
    def simulate_emotional_contagion(self, robot_id: int, 
                                     source_user_id: int) -> Dict[str, Any]:
        """模拟情感传染"""
        # 获取机器人情感
        robot_config = self.db.select_one(
            'robot_users_config',
            where='robot_id = %s',
            where_params=(robot_id,)
        )
        
        if not robot_config:
            return {'error': '机器人不存在'}
        
        robot_emotion = robot_config.get('emotional_state', 'neutral')
        
        # 获取用户情感
        user_config = self.db.select_one(
            'robot_users_config',
            where='robot_id = %s',
            where_params=(source_user_id,)
        )
        
        if not user_config:
            return {'error': '用户不存在'}
        
        user_emotion = user_config.get('emotional_state', 'neutral')
        
        # 获取关系亲密程度
        relationship = self.db.select_one(
            'robot_relationships',
            where='robot_id = %s AND target_user_id = %s',
            where_params=(robot_id, source_user_id)
        )
        
        intimacy = relationship['affinity'] / 100.0 if relationship else 0.3
        
        # 情感传染
        new_emotion = self.vad_model.emotional_contagion(
            user_emotion, robot_emotion, intimacy
        )
        
        # 更新机器人情感
        self.db.update(
            'robot_users_config',
            {'emotional_state': new_emotion},
            where='robot_id = %s',
            where_params=(robot_id,)
        )
        
        return {
            'robot_previous_emotion': robot_emotion,
            'robot_new_emotion': new_emotion,
            'user_emotion': user_emotion,
            'intimacy': intimacy,
            'contagion_strength': intimacy * 0.3
        }
    
    def get_emotion_history_analysis(self, robot_id: int, 
                                    days: int = 7) -> Dict[str, Any]:
        """获取情感历史分析"""
        # 获取情感变化记录
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        emotion_records = self.db.query(
            '''SELECT * FROM robot_learning 
            WHERE robot_id = %s 
            AND learning_type = 'emotion_change'
            AND created_at BETWEEN %s AND %s
            ORDER BY created_at ASC''',
            (robot_id, start_date, end_date)
        )
        
        if not emotion_records:
            return {'error': '无情感记录'}
        
        # 提取情感序列
        emotion_sequence = [record.get('emotion', 'neutral') for record in emotion_records]
        
        # 聚类分析
        clusters = self.vad_model.cluster_emotions(emotion_sequence, n_clusters=3)
        
        # 预测趋势
        trend = self.vad_model.predict_emotion_trend(emotion_sequence, steps=5)
        
        # 统计信息
        emotion_counts = {}
        for emotion in emotion_sequence:
            emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
        
        most_common_emotion = max(emotion_counts, key=emotion_counts.get)
        
        return {
            'emotion_sequence': emotion_sequence,
            'emotion_counts': emotion_counts,
            'most_common_emotion': most_common_emotion,
            'clusters': clusters,
            'predicted_trend': trend,
            'total_records': len(emotion_records)
        }
    
    def get_emotion_similarity(self, emotion1: str, emotion2: str) -> float:
        """获取情感相似度"""
        return self.vad_model.emotion_similarity(emotion1, emotion2)
    
    def get_emotion_intensity(self, emotion: str) -> float:
        """获取情感强度"""
        return self.vad_model.get_emotion_intensity(emotion)
    
    def get_vad_values(self, emotion: str) -> Dict[str, float]:
        """获取V-A-D值"""
        return self.vad_model.basic_emotions.get(emotion, 
                                              self.vad_model.basic_emotions['neutral'])
    
    def get_all_emotions(self) -> List[str]:
        """获取所有情感标签"""
        return list(self.vad_model.basic_emotions.keys())
    
    def get_emotion_description(self, emotion: str) -> str:
        """获取情感描述"""
        descriptions = {
            'happy': '快乐愉悦，心情舒畅',
            'sad': '悲伤难过，心情低落',
            'angry': '愤怒生气，情绪激动',
            'fear': '害怕恐惧，担忧不安',
            'disgust': '厌恶反感，不悦恶心',
            'surprise': '惊讶意外，出乎意料',
            'neutral': '平静淡然，情绪平稳',
            'excited': '兴奋激动，热情高涨',
            'calm': '平静安宁，从容淡定',
            'anxious': '焦虑紧张，不安烦躁',
            'confident': '自信满满，确信无疑',
            'nostalgic': '怀念回忆，眷恋过去',
            'grateful': '感激感谢，感恩戴德',
            'encouraging': '鼓励激励，支持加油',
            'tired': '疲惫疲倦，劳累困乏'
        }
        
        return descriptions.get(emotion, '未知情感')
    
    def suggest_emotion_regulation(self, robot_id: int) -> Dict[str, Any]:
        """建议情感调节策略"""
        # 获取当前情感
        robot_config = self.db.select_one(
            'robot_users_config',
            where='robot_id = %s',
            where_params=(robot_id,)
        )
        
        if not robot_config:
            return {'error': '机器人不存在'}
        
        current_emotion = robot_config.get('emotional_state', 'neutral')
        
        # 根据情感类型建议调节策略
        strategies = {
            'sad': [
                '听一些轻松愉快的音乐',
                '和朋友聊聊天',
                '做一些自己喜欢的事情',
                '出去走走，呼吸新鲜空气'
            ],
            'angry': [
                '深呼吸，冷静一下',
                '暂时离开当前环境',
                '进行一些体育锻炼',
                '写下来自己的感受'
            ],
            'anxious': [
                '进行冥想或放松练习',
                '制定清晰的计划',
                '寻求朋友或专业人士的支持',
                '专注于当下的事情'
            ],
            'tired': [
                '好好休息一下',
                '进行一些轻松的活动',
                '保证充足的睡眠',
                '适当减少工作强度'
            ],
            'fear': [
                '分析恐惧的来源',
                '寻求支持和帮助',
                '逐步面对恐惧',
                '学习相关的知识和技能'
            ]
        }
        
        suggested_strategies = strategies.get(current_emotion, [
            '保持积极的心态',
            '关注自己的感受',
            '适当休息和放松',
            '与朋友交流'
        ])
        
        return {
            'current_emotion': current_emotion,
            'strategies': suggested_strategies,
            'target_emotion': 'calm'
        }