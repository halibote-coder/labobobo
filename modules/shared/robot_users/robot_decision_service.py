"""
机器人决策系统
让机器人能够做出智能、人性化的决策
集成神经网络增强决策能力
"""

import random
from datetime import datetime, timedelta
from config.database import BaseMySql

try:
    from modules.shared.robot_users.robot_learning_service import RobotLearningService
except ImportError:
    import os
    import sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
    from modules.shared.robot_users.robot_learning_service import RobotLearningService

try:
    from modules.shared.robot_users.robot_neural_network_service import RobotNeuralNetworkService
    NEURAL_NETWORK_AVAILABLE = True
except ImportError:
    NEURAL_NETWORK_AVAILABLE = False
    print("[决策服务] 神经网络服务不可用，将使用规则引擎")


class RobotDecisionService:
    """机器人决策服务类"""
    
    def __init__(self, use_neural_network=True):
        self.db = BaseMySql()
        self.learning_service = RobotLearningService()
        self.use_neural_network = use_neural_network and NEURAL_NETWORK_AVAILABLE
        
        if self.use_neural_network:
            try:
                self.nn_service = RobotNeuralNetworkService()
                print("[决策服务] 神经网络服务已启用")
            except Exception as e:
                print(f"[决策服务] 神经网络服务初始化失败: {str(e)}")
                self.use_neural_network = False
                self.nn_service = None
        else:
            self.nn_service = None
        
        # 决策权重
        self.decision_weights = {
            'emotional': 0.3,  # 情感因素
            'social': 0.25,    # 社交因素
            'contextual': 0.2,  # 上下文因素
            'memory': 0.15,      # 记忆因素
            'evolution': 0.1      # 进化因素
        }
        
        # 决策阈值
        self.decision_thresholds = {
            'high_confidence': 0.8,
            'medium_confidence': 0.6,
            'low_confidence': 0.4
        }
    
    def make_posting_decision(self, robot_id):
        """做出发帖决策（优先使用神经网络）"""
        if self.use_neural_network and self.nn_service:
            try:
                nn_decision = self._make_nn_decision(robot_id)
                if nn_decision:
                    return nn_decision
            except Exception as e:
                print(f"[决策服务] 神经网络决策失败，降级到规则引擎: {str(e)}")
        
        return self._make_rule_based_decision(robot_id)
    
    def _make_nn_decision(self, robot_id):
        """使用神经网络做出决策"""
        context_features = {
            'robot_id': robot_id,
            'timestamp': datetime.now()
        }
        
        nn_result = self.nn_service.predict_decision(robot_id, context_features)
        
        if nn_result['action'] == 'post':
            return {
                'action': 'post',
                'confidence': nn_result['confidence'],
                'reason': f'神经网络预测应该发帖（置信度：{nn_result["confidence"]:.2%}）',
                'content_type': self._determine_content_type_nn(robot_id),
                'source': 'neural_network',
                'probabilities': nn_result.get('probabilities', {})
            }
        else:
            factors = self._collect_posting_factors(robot_id)
            return {
                'action': 'wait',
                'confidence': nn_result['confidence'],
                'reason': f'神经网络建议暂缓发帖（置信度：{nn_result["confidence"]:.2%}）',
                'suggested_action': self._suggest_alternative_action(factors),
                'source': 'neural_network',
                'probabilities': nn_result.get('probabilities', {})
            }
    
    def _make_rule_based_decision(self, robot_id):
        """使用规则引擎做出决策（降级方案）"""
        factors = self._collect_posting_factors(robot_id)
        decision_score = self._calculate_decision_score(factors)
        
        if decision_score >= self.decision_thresholds['high_confidence']:
            return {
                'action': 'post',
                'confidence': decision_score,
                'reason': '高度确信应该发帖',
                'content_type': self._determine_content_type(factors),
                'source': 'rule_engine'
            }
        elif decision_score >= self.decision_thresholds['medium_confidence']:
            return {
                'action': 'maybe_post',
                'confidence': decision_score,
                'reason': '可能应该发帖',
                'content_type': self._determine_content_type(factors),
                'source': 'rule_engine'
            }
        else:
            return {
                'action': 'wait',
                'confidence': decision_score,
                'reason': '暂时不发帖',
                'suggested_action': self._suggest_alternative_action(factors),
                'source': 'rule_engine'
            }
    
    def _collect_posting_factors(self, robot_id):
        """收集发帖决策因素"""
        factors = {}
        
        # 1. 情感因素
        factors['emotional'] = self._get_emotional_factor(robot_id)
        
        # 2. 社交因素
        factors['social'] = self._get_social_factor(robot_id)
        
        # 3. 上下文因素
        factors['contextual'] = self._get_contextual_factor(robot_id)
        
        # 4. 记忆因素
        factors['memory'] = self._get_memory_factor(robot_id)
        
        # 5. 进化因素
        factors['evolution'] = self._get_evolution_factor(robot_id)
        
        return factors
    
    def _get_emotional_factor(self, robot_id):
        """获取情感因素"""
        robot_config = self.db.select_one(
            'robot_users_config',
            where='robot_id = %s',
            where_params=(robot_id,)
        )
        
        if not robot_config:
            return {'score': 0.5, 'reason': '无法获取情感状态'}
        
        emotional_state = robot_config.get('emotional_state', 'neutral')
        
        # 根据情感状态评分
        emotion_scores = {
            'happy': 0.9,
            'excited': 0.95,
            'confident': 0.85,
            'calm': 0.7,
            'neutral': 0.6,
            'surprised': 0.65,
            'nostalgic': 0.5,
            'tired': 0.3,
            'anxious': 0.2,
            'angry': 0.1
        }
        
        score = emotion_scores.get(emotional_state, 0.5)
        
        return {
            'score': score,
            'emotion': emotional_state,
            'reason': f'当前情感状态：{emotional_state}'
        }
    
    def _get_social_factor(self, robot_id):
        """获取社交因素"""
        # 获取今日互动次数
        today = datetime.now().date()
        daily_stats = self.db.select_one(
            'robot_daily_stats',
            where='robot_id = %s AND stat_date = %s',
            where_params=(robot_id, today)
        )
        
        if not daily_stats:
            return {'score': 0.8, 'reason': '今日尚未互动'}
        
        total_interactions = (
            daily_stats.get('posts_count', 0) +
            daily_stats.get('likes_count', 0) +
            daily_stats.get('comments_count', 0) +
            daily_stats.get('follows_count', 0)
        )
        
        # 根据互动次数评分
        if total_interactions == 0:
            score = 0.9
            reason = '今日尚未互动，适合发帖'
        elif total_interactions < 5:
            score = 0.8
            reason = '今日互动较少，适合发帖'
        elif total_interactions < 10:
            score = 0.6
            reason = '今日互动适中，可以发帖'
        elif total_interactions < 20:
            score = 0.4
            reason = '今日互动较多，暂缓发帖'
        else:
            score = 0.2
            reason = '今日互动过多，不宜发帖'
        
        return {
            'score': score,
            'interactions': total_interactions,
            'reason': reason
        }
    
    def _get_contextual_factor(self, robot_id):
        """获取上下文因素"""
        current_hour = datetime.now().hour
        current_day = datetime.now().weekday()
        
        # 根据时间评分
        if 7 <= current_hour <= 9:
            score = 0.8
            reason = '早晨时段，适合发帖'
        elif 9 < current_hour <= 12:
            score = 0.9
            reason = '上午时段，非常适合发帖'
        elif 12 < current_hour <= 14:
            score = 0.5
            reason = '午休时段，不太适合发帖'
        elif 14 < current_hour <= 18:
            score = 0.85
            reason = '下午时段，适合发帖'
        elif 18 < current_hour <= 21:
            score = 0.95
            reason = '晚间时段，非常适合发帖'
        elif 21 < current_hour <= 23:
            score = 0.7
            reason = '深夜时段，可以发帖'
        else:
            score = 0.3
            reason = '凌晨时段，不宜发帖'
        
        # 根据星期几调整
        if current_day >= 5:  # 周末
            score *= 1.1
            reason += '，周末活跃度更高'
        
        return {
            'score': min(1.0, score),
            'hour': current_hour,
            'day': current_day,
            'reason': reason
        }
    
    def _get_memory_factor(self, robot_id):
        """获取记忆因素（使用统一的robot_learning表）"""
        # 获取最近的发帖记忆
        recent_posts = self.learning_service.get_learnings(
            robot_id=robot_id,
            learning_type='post',
            limit=5
        )
        
        if not recent_posts:
            return {'score': 0.9, 'reason': '无最近发帖记录'}
        
        # 检查是否重复
        last_post_content = recent_posts[0].get('content', '')
        last_post_time = recent_posts[0].get('created_at')
        
        # 计算距离上次发帖的时间
        hours_since_last_post = (datetime.now() - last_post_time).total_seconds() / 3600
        
        if hours_since_last_post < 2:
            score = 0.2
            reason = '距离上次发帖时间太短'
        elif hours_since_last_post < 4:
            score = 0.5
            reason = '距离上次发帖时间较短'
        elif hours_since_last_post < 8:
            score = 0.8
            reason = '距离上次发帖时间适中'
        else:
            score = 0.95
            reason = '距离上次发帖时间较长'
        
        return {
            'score': score,
            'hours_since_last_post': hours_since_last_post,
            'reason': reason
        }
    
    def _get_evolution_factor(self, robot_id):
        """获取进化因素"""
        evolution = self.db.select_one(
            'robot_evolution',
            where='robot_id = %s',
            where_params=(robot_id,)
        )
        
        if not evolution:
            return {'score': 0.5, 'reason': '无法获取进化信息'}
        
        evolution_stage = evolution.get('evolution_stage', 'newborn')
        level = evolution.get('level', 1)
        
        # 根据进化阶段评分
        stage_scores = {
            'newborn': 0.6,
            'growing': 0.7,
            'mature': 0.85,
            'wise': 0.95
        }
        
        base_score = stage_scores.get(evolution_stage, 0.5)
        
        # 根据等级微调
        if level >= 7:
            base_score *= 1.05
        elif level >= 5:
            base_score *= 1.0
        elif level >= 3:
            base_score *= 0.95
        else:
            base_score *= 0.9
        
        return {
            'score': min(1.0, base_score),
            'stage': evolution_stage,
            'level': level,
            'reason': f'进化阶段：{evolution_stage}，等级：{level}'
        }
    
    def _calculate_decision_score(self, factors):
        """计算决策分数"""
        # 加权计算
        weighted_score = (
            factors['emotional']['score'] * self.decision_weights['emotional'] +
            factors['social']['score'] * self.decision_weights['social'] +
            factors['contextual']['score'] * self.decision_weights['contextual'] +
            factors['memory']['score'] * self.decision_weights['memory'] +
            factors['evolution']['score'] * self.decision_weights['evolution']
        )
        
        return weighted_score
    
    def _determine_content_type(self, factors):
        """确定内容类型"""
        emotional_state = factors['emotional']['emotion']
        
        # 根据情感状态确定内容类型
        emotion_content_types = {
            'happy': ['mood', 'life', 'thought'],
            'excited': ['mood', 'life'],
            'confident': ['work', 'thought'],
            'calm': ['weather', 'life', 'thought'],
            'neutral': ['mood', 'weather', 'life'],
            'surprised': ['mood', 'life'],
            'nostalgic': ['thought', 'life'],
            'tired': ['mood', 'life'],
            'anxious': ['mood', 'thought'],
            'angry': ['mood', 'thought']
        }
        
        content_types = emotion_content_types.get(emotional_state, ['mood', 'life'])
        
        return random.choice(content_types)
    
    def _determine_content_type_nn(self, robot_id):
        """使用神经网络确定内容类型"""
        robot_config = self.db.select_one(
            'robot_users_config',
            where='robot_id = %s',
            where_params=(robot_id,)
        )
        
        if not robot_config:
            return 'mood'
        
        emotional_state = robot_config.get('emotional_state', 'neutral')
        profession = robot_config.get('profession', 'general')
        
        profession_content_map = {
            'programmer': ['tech', 'work', 'thought'],
            'designer': ['creative', 'life', 'thought'],
            'teacher': ['education', 'life', 'thought'],
            'doctor': ['health', 'life', 'thought'],
            'chef': ['food', 'life'],
            'photographer': ['photo', 'life', 'art'],
            'writer': ['writing', 'thought', 'life'],
            'athlete': ['sports', 'life', 'health'],
            'musician': ['music', 'art', 'life'],
            'traveler': ['travel', 'life', 'photo'],
            'model': ['photo', 'life', 'fashion'],
            'poet': ['poetry', 'art', 'thought'],
            'joke_writer': ['humor', 'life'],
            'lifewriter': ['life', 'story', 'thought'],
            'cosplayer': ['cosplay', 'anime', 'photo']
        }
        
        content_types = profession_content_map.get(profession, ['mood', 'life', 'thought'])
        
        return random.choice(content_types)
    
    def _suggest_alternative_action(self, factors):
        """建议替代行动"""
        emotional_state = factors['emotional']['emotion']
        
        # 根据情感状态建议替代行动
        alternatives = {
            'happy': ['浏览他人动态', '点赞', '评论'],
            'excited': ['浏览他人动态', '点赞', '评论'],
            'confident': ['浏览他人动态', '评论'],
            'calm': ['浏览他人动态', '阅读', '思考'],
            'neutral': ['浏览他人动态', '阅读'],
            'surprised': ['浏览他人动态', '点赞'],
            'nostalgic': ['浏览他人动态', '阅读'],
            'tired': ['休息', '浏览他人动态'],
            'anxious': ['休息', '浏览他人动态'],
            'angry': ['休息', '冷静']
        }
        
        return random.choice(alternatives.get(emotional_state, ['浏览他人动态']))
    
    def make_interaction_decision(self, robot_id, target_user_id, content_type='post'):
        """做出互动决策"""
        # 收集决策因素
        factors = self._collect_interaction_factors(robot_id, target_user_id, content_type)
        
        # 计算决策分数
        decision_score = self._calculate_interaction_decision_score(factors)
        
        # 根据分数决定是否互动
        if decision_score >= self.decision_thresholds['high_confidence']:
            return {
                'action': 'interact',
                'confidence': decision_score,
                'reason': '高度确信应该互动',
                'interaction_type': self._determine_interaction_type(factors)
            }
        elif decision_score >= self.decision_thresholds['medium_confidence']:
            return {
                'action': 'maybe_interact',
                'confidence': decision_score,
                'reason': '可能应该互动',
                'interaction_type': self._determine_interaction_type(factors)
            }
        else:
            return {
                'action': 'skip',
                'confidence': decision_score,
                'reason': '暂时不互动',
                'suggested_action': '浏览其他内容'
            }
    
    def _collect_interaction_factors(self, robot_id, target_user_id, content_type):
        """收集互动决策因素"""
        factors = {}
        
        # 1. 关系因素
        factors['relationship'] = self._get_relationship_factor(robot_id, target_user_id)
        
        # 2. 内容质量因素
        factors['content_quality'] = self._get_content_quality_factor(robot_id, content_type)
        
        # 3. 情感因素
        factors['emotional'] = self._get_emotional_factor(robot_id)
        
        # 4. 上下文因素
        factors['contextual'] = self._get_contextual_factor(robot_id)
        
        return factors
    
    def _get_relationship_factor(self, robot_id, target_user_id):
        """获取关系因素"""
        relationship = self.db.select_one(
            'robot_relationships',
            where='robot_id = %s AND target_user_id = %s',
            where_params=(robot_id, target_user_id)
        )
        
        if not relationship:
            return {'score': 0.5, 'reason': '无关系记录'}
        
        affinity = relationship.get('affinity', 0)
        interaction_count = relationship.get('interaction_count', 0)
        
        # 根据好感度评分
        if affinity >= 80:
            score = 0.95
            reason = '关系亲密，适合互动'
        elif affinity >= 60:
            score = 0.85
            reason = '关系较好，适合互动'
        elif affinity >= 40:
            score = 0.7
            reason = '关系一般，可以互动'
        elif affinity >= 20:
            score = 0.5
            reason = '关系疏远，谨慎互动'
        else:
            score = 0.3
            reason = '关系陌生，暂缓互动'
        
        # 根据互动次数调整
        if interaction_count > 10:
            score *= 1.05
            reason += '，互动频繁'
        elif interaction_count > 5:
            score *= 1.0
            reason += '，互动适中'
        else:
            score *= 0.95
            reason += '，互动较少'
        
        return {
            'score': min(1.0, score),
            'affinity': affinity,
            'interaction_count': interaction_count,
            'reason': reason
        }
    
    def _get_content_quality_factor(self, robot_id, content_type):
        """获取内容质量因素"""
        # 简化的内容质量评估
        quality_scores = {
            'post_with_image': 0.9,
            'post_with_video': 0.85,
            'post_text_only': 0.7,
            'comment_meaningful': 0.8,
            'comment_simple': 0.6,
            'comment_generic': 0.4
        }
        
        score = quality_scores.get(content_type, 0.7)
        
        return {
            'score': score,
            'content_type': content_type,
            'reason': f'内容类型：{content_type}'
        }
    
    def _calculate_interaction_decision_score(self, factors):
        """计算互动决策分数"""
        # 加权计算
        weighted_score = (
            factors['relationship']['score'] * 0.4 +
            factors['content_quality']['score'] * 0.3 +
            factors['emotional']['score'] * 0.2 +
            factors['contextual']['score'] * 0.1
        )
        
        return weighted_score
    
    def _determine_interaction_type(self, factors):
        """确定互动类型"""
        relationship_score = factors['relationship']['score']
        
        # 根据关系分数确定互动类型
        if relationship_score >= 0.9:
            interaction_types = ['comment', 'like', 'share']
        elif relationship_score >= 0.7:
            interaction_types = ['comment', 'like']
        elif relationship_score >= 0.5:
            interaction_types = ['like', 'comment']
        else:
            interaction_types = ['like']
        
        return random.choice(interaction_types)
    
    def make_content_generation_decision(self, robot_id, context_type='post'):
        """做出内容生成决策"""
        # 收集决策因素
        factors = self._collect_content_generation_factors(robot_id, context_type)
        
        # 计算决策分数
        decision_score = self._calculate_content_generation_score(factors)
        
        # 根据分数决定内容生成策略
        if decision_score >= self.decision_thresholds['high_confidence']:
            return {
                'strategy': 'creative',
                'confidence': decision_score,
                'reason': '高度确信应该生成创意内容',
                'content_style': 'original'
            }
        elif decision_score >= self.decision_thresholds['medium_confidence']:
            return {
                'strategy': 'balanced',
                'confidence': decision_score,
                'reason': '应该生成平衡内容',
                'content_style': 'mixed'
            }
        else:
            return {
                'strategy': 'conservative',
                'confidence': decision_score,
                'reason': '应该生成保守内容',
                'content_style': 'safe'
            }
    
    def _collect_content_generation_factors(self, robot_id, context_type):
        """收集内容生成决策因素"""
        factors = {}
        
        # 1. 情感因素
        factors['emotional'] = self._get_emotional_factor(robot_id)
        
        # 2. 进化因素
        factors['evolution'] = self._get_evolution_factor(robot_id)
        
        # 3. 记忆因素
        factors['memory'] = self._get_memory_factor(robot_id)
        
        # 4. 上下文因素
        factors['contextual'] = self._get_contextual_factor(robot_id)
        
        return factors
    
    def _calculate_content_generation_score(self, factors):
        """计算内容生成决策分数"""
        # 加权计算
        weighted_score = (
            factors['emotional']['score'] * 0.3 +
            factors['evolution']['score'] * 0.3 +
            factors['memory']['score'] * 0.2 +
            factors['contextual']['score'] * 0.2
        )
        
        return weighted_score
    
    def make_rest_decision(self, robot_id):
        """做出休息决策"""
        # 收集决策因素
        factors = self._collect_rest_factors(robot_id)
        
        # 计算决策分数
        decision_score = self._calculate_rest_score(factors)
        
        # 根据分数决定是否休息
        if decision_score >= self.decision_thresholds['high_confidence']:
            return {
                'action': 'rest',
                'confidence': decision_score,
                'reason': '高度确信应该休息',
                'rest_duration': self._determine_rest_duration(factors)
            }
        elif decision_score >= self.decision_thresholds['medium_confidence']:
            return {
                'action': 'maybe_rest',
                'confidence': decision_score,
                'reason': '可能应该休息',
                'rest_duration': self._determine_rest_duration(factors)
            }
        else:
            return {
                'action': 'continue',
                'confidence': decision_score,
                'reason': '可以继续活动',
                'suggested_action': '适度互动'
            }
    
    def _collect_rest_factors(self, robot_id):
        """收集休息决策因素"""
        factors = {}
        
        # 1. 疲劳因素
        factors['fatigue'] = self._get_fatigue_factor(robot_id)
        
        # 2. 时间因素
        factors['time'] = self._get_time_factor(robot_id)
        
        # 3. 情感因素
        factors['emotional'] = self._get_emotional_factor(robot_id)
        
        return factors
    
    def _get_fatigue_factor(self, robot_id):
        """获取疲劳因素"""
        # 获取今日互动次数
        today = datetime.now().date()
        daily_stats = self.db.select_one(
            'robot_daily_stats',
            where='robot_id = %s AND stat_date = %s',
            where_params=(robot_id, today)
        )
        
        if not daily_stats:
            return {'score': 0.2, 'reason': '今日尚未活动'}
        
        total_interactions = (
            daily_stats.get('posts_count', 0) +
            daily_stats.get('likes_count', 0) +
            daily_stats.get('comments_count', 0) +
            daily_stats.get('follows_count', 0)
        )
        
        # 根据互动次数评分
        if total_interactions < 10:
            score = 0.3
            reason = '活动较少，无需休息'
        elif total_interactions < 20:
            score = 0.5
            reason = '活动适中，可以继续'
        elif total_interactions < 30:
            score = 0.7
            reason = '活动较多，建议休息'
        elif total_interactions < 50:
            score = 0.85
            reason = '活动很多，应该休息'
        else:
            score = 0.95
            reason = '活动过多，必须休息'
        
        return {
            'score': score,
            'interactions': total_interactions,
            'reason': reason
        }
    
    def _get_time_factor(self, robot_id):
        """获取时间因素"""
        current_hour = datetime.now().hour
        
        # 根据时间评分
        if 0 <= current_hour < 6:
            score = 0.95
            reason = '深夜时段，适合休息'
        elif 6 <= current_hour < 8:
            score = 0.7
            reason = '清晨时段，可以休息'
        elif 8 <= current_hour < 12:
            score = 0.4
            reason = '上午时段，不宜休息'
        elif 12 <= current_hour < 14:
            score = 0.6
            reason = '午休时段，可以休息'
        elif 14 <= current_hour < 18:
            score = 0.3
            reason = '下午时段，不宜休息'
        elif 18 <= current_hour < 22:
            score = 0.5
            reason = '晚间时段，可以适度休息'
        else:
            score = 0.8
            reason = '深夜时段，适合休息'
        
        return {
            'score': score,
            'hour': current_hour,
            'reason': reason
        }
    
    def _calculate_rest_score(self, factors):
        """计算休息决策分数"""
        # 加权计算
        weighted_score = (
            factors['fatigue']['score'] * 0.5 +
            factors['time']['score'] * 0.3 +
            factors['emotional']['score'] * 0.2
        )
        
        return weighted_score
    
    def _determine_rest_duration(self, factors):
        """确定休息时长"""
        fatigue_score = factors['fatigue']['score']
        
        if fatigue_score >= 0.9:
            return 'long'  # 长时间休息（2-4小时）
        elif fatigue_score >= 0.7:
            return 'medium'  # 中等休息（1-2小时）
        elif fatigue_score >= 0.5:
            return 'short'  # 短时间休息（30分钟-1小时）
        else:
            return 'minimal'  # 最小休息（15-30分钟）
    
    def get_decision_summary(self, robot_id):
        """获取决策总结"""
        # 收集所有决策
        posting_decision = self.make_posting_decision(robot_id)
        rest_decision = self.make_rest_decision(robot_id)
        
        summary = {
            'posting': posting_decision,
            'rest': rest_decision,
            'overall_recommendation': self._get_overall_recommendation(posting_decision, rest_decision)
        }
        
        return summary
    
    def _get_overall_recommendation(self, posting_decision, rest_decision):
        """获取总体建议"""
        if posting_decision['action'] == 'post' and rest_decision['action'] == 'continue':
            return '建议发帖并继续活动'
        elif posting_decision['action'] == 'post' and rest_decision['action'] == 'rest':
            return '建议发帖后适度休息'
        elif posting_decision['action'] == 'wait' and rest_decision['action'] == 'rest':
            return '建议休息，暂不发帖'
        elif posting_decision['action'] == 'wait' and rest_decision['action'] == 'continue':
            return '建议浏览内容，暂不发帖'
        else:
            return '建议适度活动'
