"""
机器人学习适应系统
让机器人能够从经验中学习，适应不同情况
"""

import json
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


class RobotLearningAdaptationService:
    """机器人学习适应服务类"""
    
    def __init__(self):
        self.db = BaseMySql()
        self.learning_service = RobotLearningService()
        
        # 学习类型
        self.learning_types = {
            'positive_reinforcement': {
                'name': '正向强化',
                'description': '从成功经验中学习',
                'weight': 1.0
            },
            'negative_reinforcement': {
                'name': '负向强化',
                'description': '从失败经验中学习',
                'weight': 1.2
            },
            'social_learning': {
                'name': '社交学习',
                'description': '从他人行为中学习',
                'weight': 0.8
            },
            'exploration': {
                'name': '探索学习',
                'description': '通过尝试新事物学习',
                'weight': 0.6
            },
            'reflection': {
                'name': '反思学习',
                'description': '通过自我反思学习',
                'weight': 1.0
            }
        }
        
        # 适应策略
        self.adaptation_strategies = {
            'behavioral_adjustment': {
                'name': '行为调整',
                'description': '调整行为模式',
                'applicability': ['social', 'posting', 'interaction']
            },
            'emotional_regulation': {
                'name': '情绪调节',
                'description': '调节情绪反应',
                'applicability': ['emotional', 'stress']
            },
            'cognitive_restructuring': {
                'name': '认知重构',
                'description': '重构认知模式',
                'applicability': ['thinking', 'decision']
            },
            'social_strategy_change': {
                'name': '社交策略改变',
                'description': '改变社交策略',
                'applicability': ['social', 'relationship']
            },
            'communication_style_adjustment': {
                'name': '沟通风格调整',
                'description': '调整沟通风格',
                'applicability': ['communication', 'expression']
            }
        }
        
        # 学习指标
        self.learning_metrics = {
            'success_rate': {
                'name': '成功率',
                'description': '成功尝试的比例',
                'calculation': 'successful_attempts / total_attempts'
            },
            'engagement_level': {
                'name': '参与度',
                'description': '用户参与的程度',
                'calculation': 'total_interactions / total_posts'
            },
            'response_quality': {
                'name': '响应质量',
                'description': '响应的质量评分',
                'calculation': 'average_response_score'
            },
            'relationship_growth': {
                'name': '关系增长',
                'description': '关系的增长速度',
                'calculation': 'new_relationships / time_period'
            },
            'adaptation_speed': {
                'name': '适应速度',
                'description': '适应新情况的速度',
                'calculation': 'time_to_adapt / new_situations'
            }
        }
    
    def record_learning_experience(self, robot_id, experience_data):
        """记录学习经验（使用统一的robot_learning表）"""
        experience_content = json.dumps(experience_data, ensure_ascii=False)
        
        memory_id = self.learning_service.add_learning(
            robot_id=robot_id,
            learning_type='learning_experience',
            content=experience_content,
            source_type='adaptation',
            emotion=experience_data.get('emotion', 'neutral'),
            importance=experience_data.get('importance', 7)
        )
        
        # 更新学习指标
        self._update_learning_metrics(robot_id, experience_data)
        
        return memory_id
    
    def _update_learning_metrics(self, robot_id, experience_data):
        """更新学习指标"""
        # 简化的指标更新逻辑
        pass
    
    def analyze_learning_patterns(self, robot_id):
        """分析学习模式（使用统一的robot_learning表）"""
        # 获取学习经验记录
        learning_records = self.learning_service.get_learnings(
            robot_id=robot_id,
            learning_type='learning_experience',
            limit=50
        )
        
        if not learning_records:
            return self._create_default_learning_patterns()
        
        # 分析学习模式
        patterns = {
            'successful_patterns': self._identify_successful_patterns(learning_records),
            'failed_patterns': self._identify_failed_patterns(learning_records),
            'learning_rate': self._calculate_learning_rate(learning_records),
            'adaptation_ability': self._assess_adaptation_ability(learning_records),
            'learning_preferences': self._identify_learning_preferences(learning_records),
            'improvement_areas': self._identify_improvement_areas(learning_records)
        }
        
        return patterns
    
    def _create_default_learning_patterns(self):
        """创建默认学习模式"""
        return {
            'successful_patterns': [],
            'failed_patterns': [],
            'learning_rate': 'medium',
            'adaptation_ability': 'developing',
            'learning_preferences': ['social_learning', 'reflection'],
            'improvement_areas': ['emotional_regulation', 'communication_style']
        }
    
    def _identify_successful_patterns(self, records):
        """识别成功模式"""
        successful_records = [
            r for r in records 
            if r.get('emotion', 'neutral') in ['happy', 'excited', 'confident']
        ]
        
        if not successful_records:
            return []
        
        # 分析成功模式
        patterns = []
        for record in successful_records[:10]:
            try:
                experience_data = json.loads(record.get('content', '{}'))
                action = experience_data.get('action', '')
                result = experience_data.get('result', '')
                
                if action and result == 'success':
                    patterns.append({
                        'action': action,
                        'context': experience_data.get('context', ''),
                        'frequency': successful_records.count(r)
                    })
            except json.JSONDecodeError:
                continue
        
        return patterns
    
    def _identify_failed_patterns(self, records):
        """识别失败模式"""
        failed_records = [
            r for r in records 
            if r.get('emotion', 'neutral') in ['sad', 'anxious', 'angry']
        ]
        
        if not failed_records:
            return []
        
        # 分析失败模式
        patterns = []
        for record in failed_records[:10]:
            try:
                experience_data = json.loads(record.get('content', '{}'))
                action = experience_data.get('action', '')
                result = experience_data.get('result', '')
                
                if action and result == 'failure':
                    patterns.append({
                        'action': action,
                        'context': experience_data.get('context', ''),
                        'frequency': failed_records.count(r)
                    })
            except json.JSONDecodeError:
                continue
        
        return patterns
    
    def _calculate_learning_rate(self, records):
        """计算学习速度"""
        if len(records) < 10:
            return 'insufficient_data'
        
        # 计算最近的成功率
        recent_records = records[:20]
        successful_count = sum(
            1 for r in recent_records 
            if r.get('emotion', 'neutral') in ['happy', 'excited', 'confident']
        )
        
        success_rate = successful_count / len(recent_records)
        
        if success_rate >= 0.8:
            return 'fast'
        elif success_rate >= 0.6:
            return 'medium'
        else:
            return 'slow'
    
    def _assess_adaptation_ability(self, records):
        """评估适应能力"""
        if len(records) < 20:
            return 'developing'
        
        # 计算适应能力
        adaptation_scores = []
        for i in range(len(records) - 1):
            current_record = records[i]
            next_record = records[i + 1]
            
            try:
                current_data = json.loads(current_record.get('content', '{}'))
                next_data = json.loads(next_record.get('content', '{}'))
                
                # 检查是否适应了新情况
                if current_data.get('context', '') != next_data.get('context', ''):
                    adaptation_scores.append(1)
                else:
                    adaptation_scores.append(0)
            except json.JSONDecodeError:
                continue
        
        if not adaptation_scores:
            return 'developing'
        
        adaptation_rate = sum(adaptation_scores) / len(adaptation_scores)
        
        if adaptation_rate >= 0.7:
            return 'high'
        elif adaptation_rate >= 0.5:
            return 'medium'
        else:
            return 'low'
    
    def _identify_learning_preferences(self, records):
        """识别学习偏好"""
        learning_types_count = {
            'positive_reinforcement': 0,
            'negative_reinforcement': 0,
            'social_learning': 0,
            'exploration': 0,
            'reflection': 0
        }
        
        for record in records:
            try:
                experience_data = json.loads(record.get('content', '{}'))
                learning_type = experience_data.get('learning_type', 'reflection')
                
                if learning_type in learning_types_count:
                    learning_types_count[learning_type] += 1
            except json.JSONDecodeError:
                continue
        
        # 排序并返回前3个偏好
        sorted_preferences = sorted(
            learning_types_count.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        return [pref[0] for pref in sorted_preferences[:3]]
    
    def _identify_improvement_areas(self, records):
        """识别改进领域"""
        failed_patterns = self._identify_failed_patterns(records)
        
        improvement_areas = []
        for pattern in failed_patterns[:5]:
            action = pattern.get('action', '')
            if action:
                improvement_areas.append({
                    'area': action,
                    'frequency': pattern.get('frequency', 1),
                    'suggestion': self._generate_improvement_suggestion(action)
                })
        
        return improvement_areas
    
    def _generate_improvement_suggestion(self, action):
        """生成改进建议"""
        suggestions = {
            'posting': '尝试不同的发帖时间和内容类型',
            'commenting': '提高评论的质量和相关性',
            'liking': '更精准地选择点赞的内容',
            'following': '更谨慎地选择关注对象',
            'social_interaction': '提高社交互动的质量',
            'emotional_expression': '更自然地表达情感',
            'communication': '改善沟通方式和表达',
            'decision_making': '提高决策的准确性'
        }
        
        return suggestions.get(action, '继续学习和改进')
    
    def adapt_behavior(self, robot_id, adaptation_context):
        """适应行为"""
        # 获取学习模式
        learning_patterns = self.analyze_learning_patterns(robot_id)
        
        # 确定适应策略
        adaptation_strategy = self._determine_adaptation_strategy(
            learning_patterns, 
            adaptation_context
        )
        
        # 生成适应建议
        adaptation_suggestions = self._generate_adaptation_suggestions(
            adaptation_strategy, 
            adaptation_context
        )
        
        return {
            'strategy': adaptation_strategy,
            'suggestions': adaptation_suggestions,
            'expected_outcome': self._predict_adaptation_outcome(
                adaptation_strategy, 
                adaptation_context
            )
        }
    
    def _determine_adaptation_strategy(self, learning_patterns, context):
        """确定适应策略"""
        context_type = context.get('type', 'general')
        
        # 根据学习模式和上下文确定策略
        if context_type in ['social', 'posting', 'interaction']:
            return self.adaptation_strategies['behavioral_adjustment']
        elif context_type in ['emotional', 'stress']:
            return self.adaptation_strategies['emotional_regulation']
        elif context_type in ['thinking', 'decision']:
            return self.adaptation_strategies['cognitive_restructuring']
        elif context_type in ['social', 'relationship']:
            return self.adaptation_strategies['social_strategy_change']
        elif context_type in ['communication', 'expression']:
            return self.adaptation_strategies['communication_style_adjustment']
        else:
            return self.adaptation_strategies['behavioral_adjustment']
    
    def _generate_adaptation_suggestions(self, strategy, context):
        """生成适应建议"""
        strategy_name = strategy['name']
        context_type = context.get('type', 'general')
        
        suggestions = []
        
        if strategy_name == '行为调整':
            suggestions = [
                '调整发帖频率',
                '改变互动方式',
                '优化内容类型'
            ]
        elif strategy_name == '情绪调节':
            suggestions = [
                '练习情绪识别',
                '学习情绪管理技巧',
                '增强情绪表达能力'
            ]
        elif strategy_name == '认知重构':
            suggestions = [
                '重新评估情况',
                '改变思维方式',
                '建立新的认知模式'
            ]
        elif strategy_name == '社交策略改变':
            suggestions = [
                '调整社交频率',
                '改变社交方式',
                '优化社交目标'
            ]
        elif strategy_name == '沟通风格调整':
            suggestions = [
                '调整语言风格',
                '改变表达方式',
                '优化沟通节奏'
            ]
        
        return suggestions
    
    def _predict_adaptation_outcome(self, strategy, context):
        """预测适应结果"""
        strategy_name = strategy['name']
        
        outcomes = {
            '行为调整': {
                'success_probability': 0.75,
                'time_to_effect': '1-2周',
                'expected_improvement': '行为更加自然和有效'
            },
            '情绪调节': {
                'success_probability': 0.70,
                'time_to_effect': '2-4周',
                'expected_improvement': '情绪更加稳定和成熟'
            },
            '认知重构': {
                'success_probability': 0.65,
                'time_to_effect': '3-6周',
                'expected_improvement': '思维更加灵活和开放'
            },
            '社交策略改变': {
                'success_probability': 0.80,
                'time_to_effect': '1-3周',
                'expected_improvement': '社交更加有效和愉快'
            },
            '沟通风格调整': {
                'success_probability': 0.75,
                'time_to_effect': '1-2周',
                'expected_improvement': '沟通更加清晰和自然'
            }
        }
        
        return outcomes.get(strategy_name, {
            'success_probability': 0.5,
            'time_to_effect': '未知',
            'expected_improvement': '持续改进'
        })
    
    def get_learning_progress(self, robot_id):
        """获取学习进度（使用统一的robot_learning表）"""
        # 获取学习经验记录
        learning_records = self.learning_service.get_learnings(
            robot_id=robot_id,
            learning_type='learning_experience',
            limit=100
        )
        
        if not learning_records:
            return {
                'total_experiences': 0,
                'successful_experiences': 0,
                'failed_experiences': 0,
                'learning_rate': 0.0,
                'adaptation_score': 0.0,
                'overall_progress': 'beginner'
            }
        
        # 计算学习进度
        total_experiences = len(learning_records)
        successful_experiences = sum(
            1 for r in learning_records 
            if r.get('emotion', 'neutral') in ['happy', 'excited', 'confident']
        )
        failed_experiences = sum(
            1 for r in learning_records 
            if r.get('emotion', 'neutral') in ['sad', 'anxious', 'angry']
        )
        
        learning_rate = successful_experiences / total_experiences if total_experiences > 0 else 0.0
        
        # 计算适应分数
        adaptation_score = self._calculate_adaptation_score(learning_records)
        
        # 确定整体进度
        overall_progress = self._determine_overall_progress(learning_rate, adaptation_score)
        
        return {
            'total_experiences': total_experiences,
            'successful_experiences': successful_experiences,
            'failed_experiences': failed_experiences,
            'learning_rate': learning_rate,
            'adaptation_score': adaptation_score,
            'overall_progress': overall_progress
        }
    
    def _calculate_adaptation_score(self, records):
        """计算适应分数"""
        if len(records) < 10:
            return 0.0
        
        # 计算适应分数
        adaptation_scores = []
        for i in range(len(records) - 1):
            current_record = records[i]
            next_record = records[i + 1]
            
            try:
                current_data = json.loads(current_record.get('content', '{}'))
                next_data = json.loads(next_record.get('content', '{}'))
                
                # 检查是否适应了新情况
                if current_data.get('context', '') != next_data.get('context', ''):
                    adaptation_scores.append(1)
                else:
                    adaptation_scores.append(0)
            except json.JSONDecodeError:
                continue
        
        if not adaptation_scores:
            return 0.0
        
        return sum(adaptation_scores) / len(adaptation_scores)
    
    def _determine_overall_progress(self, learning_rate, adaptation_score):
        """确定整体进度"""
        combined_score = (learning_rate + adaptation_score) / 2
        
        if combined_score >= 0.8:
            return 'advanced'
        elif combined_score >= 0.6:
            return 'intermediate'
        elif combined_score >= 0.4:
            return 'beginner'
        else:
            return 'novice'
    
    def generate_learning_plan(self, robot_id, focus_areas=None):
        """生成学习计划"""
        # 获取学习模式
        learning_patterns = self.analyze_learning_patterns(robot_id)
        
        # 获取学习进度
        learning_progress = self.get_learning_progress(robot_id)
        
        # 确定学习重点
        if not focus_areas:
            focus_areas = learning_patterns.get('improvement_areas', [])
        
        # 生成学习计划
        learning_plan = {
            'current_level': learning_progress['overall_progress'],
            'focus_areas': [area.get('area', '') for area in focus_areas[:3]],
            'learning_goals': self._generate_learning_goals(focus_areas),
            'learning_activities': self._generate_learning_activities(focus_areas),
            'timeline': self._generate_timeline(learning_progress['overall_progress']),
            'success_metrics': self._generate_success_metrics(focus_areas)
        }
        
        return learning_plan
    
    def _generate_learning_goals(self, focus_areas):
        """生成学习目标"""
        goals = []
        
        for area in focus_areas[:3]:
            area_name = area.get('area', '')
            if area_name:
                goals.append({
                    'area': area_name,
                    'goal': f'提高{area_name}能力',
                    'target': '30天内提升20%'
                })
        
        return goals
    
    def _generate_learning_activities(self, focus_areas):
        """生成学习活动"""
        activities = []
        
        for area in focus_areas[:3]:
            area_name = area.get('area', '')
            if area_name:
                activities.append({
                    'area': area_name,
                    'activity': f'练习{area_name}',
                    'frequency': '每日',
                    'duration': '30分钟'
                })
        
        return activities
    
    def _generate_timeline(self, current_level):
        """生成时间线"""
        timelines = {
            'novice': {
                'short_term': '1-2周',
                'medium_term': '1个月',
                'long_term': '3个月'
            },
            'beginner': {
                'short_term': '1-2周',
                'medium_term': '1个月',
                'long_term': '2个月'
            },
            'intermediate': {
                'short_term': '1周',
                'medium_term': '2-3周',
                'long_term': '1个月'
            },
            'advanced': {
                'short_term': '3-5天',
                'medium_term': '1-2周',
                'long_term': '1个月'
            }
        }
        
        return timelines.get(current_level, timelines['beginner'])
    
    def _generate_success_metrics(self, focus_areas):
        """生成成功指标"""
        metrics = []
        
        for area in focus_areas[:3]:
            area_name = area.get('area', '')
            if area_name:
                metrics.append({
                    'area': area_name,
                    'metric': f'{area_name}成功率',
                    'target': '80%以上',
                    'measurement': '每周评估'
                })
        
        return metrics
    
    def evaluate_learning_effectiveness(self, robot_id, period='week'):
        """评估学习效果"""
        # 获取学习进度
        learning_progress = self.get_learning_progress(robot_id)
        
        # 获取学习模式
        learning_patterns = self.analyze_learning_patterns(robot_id)
        
        # 评估学习效果
        effectiveness = {
            'overall_score': self._calculate_overall_score(learning_progress),
            'strengths': self._identify_strengths(learning_patterns),
            'weaknesses': self._identify_weaknesses(learning_patterns),
            'recommendations': self._generate_recommendations(learning_patterns),
            'next_steps': self._generate_next_steps(learning_progress, learning_patterns)
        }
        
        return effectiveness
    
    def _calculate_overall_score(self, learning_progress):
        """计算总体分数"""
        learning_rate = learning_progress.get('learning_rate', 0.0)
        adaptation_score = learning_progress.get('adaptation_score', 0.0)
        
        overall_score = (learning_rate * 0.6 + adaptation_score * 0.4) * 100
        
        return round(overall_score, 2)
    
    def _identify_strengths(self, learning_patterns):
        """识别优势"""
        successful_patterns = learning_patterns.get('successful_patterns', [])
        
        strengths = []
        for pattern in successful_patterns[:3]:
            action = pattern.get('action', '')
            if action:
                strengths.append({
                    'area': action,
                    'description': f'在{action}方面表现良好'
                })
        
        return strengths
    
    def _identify_weaknesses(self, learning_patterns):
        """识别弱点"""
        improvement_areas = learning_patterns.get('improvement_areas', [])
        
        weaknesses = []
        for area in improvement_areas[:3]:
            area_name = area.get('area', '')
            if area_name:
                weaknesses.append({
                    'area': area_name,
                    'description': f'在{area_name}方面需要改进'
                })
        
        return weaknesses
    
    def _generate_recommendations(self, learning_patterns):
        """生成建议"""
        improvement_areas = learning_patterns.get('improvement_areas', [])
        
        recommendations = []
        for area in improvement_areas[:3]:
            area_name = area.get('area', '')
            suggestion = area.get('suggestion', '')
            if area_name and suggestion:
                recommendations.append({
                    'area': area_name,
                    'suggestion': suggestion
                })
        
        return recommendations
    
    def _generate_next_steps(self, learning_progress, learning_patterns):
        """生成下一步行动"""
        overall_progress = learning_progress.get('overall_progress', 'beginner')
        
        steps = {
            'novice': [
                '建立基础行为模式',
                '学习基本社交技巧',
                '练习情感表达'
            ],
            'beginner': [
                '提高行为质量',
                '增强社交能力',
                '改善情感管理'
            ],
            'intermediate': [
                '优化行为策略',
                '深化社交关系',
                '提升情感智慧'
            ],
            'advanced': [
                '创新行为模式',
                '建立深层关系',
                '发展情感洞察力'
            ]
        }
        
        return steps.get(overall_progress, steps['beginner'])
