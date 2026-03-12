"""
自我反思机制（元认知）服务
实现元认知、自我监控、策略调整、认知偏差检测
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
    print("[警告] PyTorch未安装，元认知功能将使用简化版本")


class CognitiveBias:
    """认知偏差"""
    
    def __init__(self, bias_id: str, bias_type: str, description: str):
        self.bias_id = bias_id
        self.bias_type = bias_type
        self.description = description
        self.detection_count = 0
        self.correction_count = 0
        self.last_detected = None
        self.last_corrected = None
    
    def detect(self, decision: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """检测偏差"""
        detection = None
        
        # 根据偏差类型检测
        if self.bias_type == 'confirmation_bias':
            detection = self._detect_confirmation_bias(decision)
        elif self.bias_type == 'anchoring_bias':
            detection = self._detect_anchoring_bias(decision)
        elif self.bias_type == 'availability_heuristic':
            detection = self._detect_availability_heuristic(decision)
        elif self.bias_type == 'sunk_cost_fallacy':
            detection = self._detect_sunk_cost_fallacy(decision)
        
        if detection:
            self.detection_count += 1
            self.last_detected = datetime.now()
        
        return detection
    
    def _detect_confirmation_bias(self, decision: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """检测确认偏差"""
        # 检查是否只考虑支持性证据
        considered_evidence = decision.get('considered_evidence', [])
        if considered_evidence:
            supportive = sum(1 for e in considered_evidence if e.get('supportive', False))
            total = len(considered_evidence)
            
            if supportive / total > 0.8:  # 80%以上是支持性证据
                return {
                    'bias_type': 'confirmation_bias',
                    'severity': 'high',
                    'description': '主要考虑支持性证据，忽视反对证据',
                    'suggestion': '考虑更多反对性证据'
                }
        
        return None
    
    def _detect_anchoring_bias(self, decision: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """检测锚定偏差"""
        # 检查是否过度依赖初始信息
        initial_info = decision.get('initial_information', {})
        final_decision = decision.get('final_decision', {})
        
        if initial_info and final_decision:
            # 简化检查：如果最终决策与初始信息高度相似
            similarity = self._compute_similarity(initial_info, final_decision)
            if similarity > 0.8:
                return {
                    'bias_type': 'anchoring_bias',
                    'severity': 'medium',
                    'description': '过度依赖初始信息',
                    'suggestion': '考虑更多替代方案'
                }
        
        return None
    
    def _detect_availability_heuristic(self, decision: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """检测可得性启发式"""
        # 检查是否只考虑容易想到的选项
        considered_options = decision.get('considered_options', [])
        if considered_options:
            # 检查选项多样性
            option_types = set(type(opt) for opt in considered_options)
            if len(option_types) < 2:
                return {
                    'bias_type': 'availability_heuristic',
                    'severity': 'medium',
                    'description': '只考虑容易想到的选项',
                    'suggestion': '探索更多样化的选项'
                }
        
        return None
    
    def _detect_sunk_cost_fallacy(self, decision: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """检测沉没成本谬误"""
        # 检查是否因为已投入成本而坚持错误决策
        past_investments = decision.get('past_investments', 0)
        expected_value = decision.get('expected_value', 0)
        alternative_value = decision.get('alternative_value', 0)
        
        if past_investments > 0 and alternative_value > expected_value:
            return {
                'bias_type': 'sunk_cost_fallacy',
                'severity': 'high',
                'description': '因为已投入成本而坚持低价值选项',
                'suggestion': '基于未来价值而非过去投入做决策'
            }
        
        return None
    
    def _compute_similarity(self, dict1: Dict[str, Any], dict2: Dict[str, Any]) -> float:
        """计算相似度"""
        keys1 = set(dict1.keys())
        keys2 = set(dict2.keys())
        common_keys = keys1 & keys2
        
        if not common_keys:
            return 0.0
        
        similarities = []
        for key in common_keys:
            val1 = dict1[key]
            val2 = dict2[key]
            
            if isinstance(val1, (int, float)) and isinstance(val2, (int, float)):
                # 数值相似度
                max_val = max(abs(val1), abs(val2))
                if max_val > 0:
                    sim = 1.0 - abs(val1 - val2) / max_val
                    similarities.append(sim)
            elif val1 == val2:
                similarities.append(1.0)
            else:
                similarities.append(0.0)
        
        return np.mean(similarities) if similarities else 0.0
    
    def correct(self, decision: Dict[str, Any]) -> Dict[str, Any]:
        """纠正偏差"""
        correction = self.detect(decision)
        
        if correction:
            self.correction_count += 1
            self.last_corrected = datetime.now()
            
            # 应用纠正
            corrected_decision = decision.copy()
            corrected_decision['bias_detected'] = correction
            corrected_decision['bias_corrected'] = True
            
            return corrected_decision
        
        return decision
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'bias_id': self.bias_id,
            'bias_type': self.bias_type,
            'description': self.description,
            'detection_count': self.detection_count,
            'correction_count': self.correction_count,
            'last_detected': self.last_detected.isoformat() if self.last_detected else None,
            'last_corrected': self.last_corrected.isoformat() if self.last_corrected else None
        }


class MetacognitiveMonitor:
    """元认知监控"""
    
    def __init__(self, monitor_id: str = 'default'):
        self.monitor_id = monitor_id
        self.performance_history = deque(maxlen=1000)
        self.confidence_history = deque(maxlen=1000)
        self.strategy_effectiveness = defaultdict(list)
        
        # 元认知指标
        self.metrics = {
            'accuracy': 0.0,
            'confidence': 0.0,
            'calibration': 0.0,
            'strategic_thinking': 0.0
        }
    
    def record_performance(self, task_id: str, performance: Dict[str, Any]):
        """记录表现"""
        record = {
            'task_id': task_id,
            'timestamp': datetime.now(),
            'performance': performance
        }
        self.performance_history.append(record)
        
        # 更新指标
        self._update_metrics()
    
    def record_confidence(self, task_id: str, confidence: float, actual_success: bool):
        """记录置信度"""
        record = {
            'task_id': task_id,
            'timestamp': datetime.now(),
            'confidence': confidence,
            'actual_success': actual_success
        }
        self.confidence_history.append(record)
        
        # 更新校准度
        self._update_calibration()
    
    def _update_metrics(self):
        """更新元认知指标"""
        if not self.performance_history:
            return
        
        # 准确率
        recent_performances = list(self.performance_history)[-100:]
        accuracies = [p['performance'].get('accuracy', 0.5) 
                      for p in recent_performances]
        self.metrics['accuracy'] = np.mean(accuracies)
        
        # 策略思维
        strategic_scores = [p['performance'].get('strategic_score', 0.5)
                          for p in recent_performances]
        self.metrics['strategic_thinking'] = np.mean(strategic_scores)
    
    def _update_calibration(self):
        """更新校准度"""
        if not self.confidence_history:
            return
        
        recent_confidences = list(self.confidence_history)[-100:]
        
        # 计算校准度（置信度与实际成功率的相关性）
        confidences = [r['confidence'] for r in recent_confidences]
        successes = [1.0 if r['actual_success'] else 0.0 for r in recent_confidences]
        
        if len(confidences) > 1:
            correlation = np.corrcoef(confidences, successes)[0, 1]
            self.metrics['calibration'] = abs(correlation) if not np.isnan(correlation) else 0.0
        
        self.metrics['confidence'] = np.mean(confidences)
    
    def evaluate_strategy(self, strategy_id: str, effectiveness: float):
        """评估策略有效性"""
        self.strategy_effectiveness[strategy_id].append({
            'timestamp': datetime.now(),
            'effectiveness': effectiveness
        })
        
        # 限制历史记录
        if len(self.strategy_effectiveness[strategy_id]) > 100:
            self.strategy_effectiveness[strategy_id] = self.strategy_effectiveness[strategy_id][-100:]
    
    def get_best_strategy(self) -> Optional[Tuple[str, float]]:
        """获取最佳策略"""
        if not self.strategy_effectiveness:
            return None
        
        best_strategy = None
        best_effectiveness = 0.0
        
        for strategy_id, history in self.strategy_effectiveness.items():
            if history:
                avg_effectiveness = np.mean([h['effectiveness'] for h in history])
                if avg_effectiveness > best_effectiveness:
                    best_strategy = strategy_id
                    best_effectiveness = avg_effectiveness
        
        return (best_strategy, best_effectiveness) if best_strategy else None
    
    def detect_cognitive_bias(self, bias_type: str = 'general') -> Dict[str, Any]:
        """检测认知偏差"""
        bias_types = ['confirmation_bias', 'anchoring_bias', 'availability_heuristic', 'sunk_cost_fallacy']
        
        detected_biases = []
        for btype in bias_types:
            if bias_type == 'general' or bias_type == btype:
                bias = CognitiveBias(btype, btype, f'{btype} detection')
                detection = bias.detect({'considered_evidence': [], 'considered_options': []})
                if detection:
                    detected_biases.append(detection)
        
        return {
            'bias_type_checked': bias_type,
            'detected_biases': detected_biases,
            'bias_count': len(detected_biases),
            'recommendation': 'Review decision process for potential biases' if detected_biases else 'No significant biases detected'
        }
    
    def perform_self_reflection(self, robot_id: int, context: Dict[str, Any],
                                performance_metrics: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """执行自我反思"""
        metrics = performance_metrics or self.metrics
        
        reflection = {
            'robot_id': robot_id,
            'timestamp': datetime.now().isoformat(),
            'current_metrics': metrics,
            'performance_trend': 'stable',
            'confidence_calibration': metrics.get('calibration', 0.5),
            'strategic_assessment': {
                'best_strategy': self.get_best_strategy(),
                'strategy_count': len(self.strategy_effectiveness)
            },
            'improvement_areas': [],
            'recommendations': []
        }
        
        if metrics.get('accuracy', 0) < 0.7:
            reflection['improvement_areas'].append('accuracy')
            reflection['recommendations'].append('Consider gathering more training data')
        
        if metrics.get('calibration', 0) < 0.5:
            reflection['improvement_areas'].append('calibration')
            reflection['recommendations'].append('Review confidence estimation process')
        
        return reflection
    
    def assess_cognitive_state(self) -> Dict[str, Any]:
        """评估认知状态"""
        return {
            'cognitive_load': 0.5,
            'attention_level': 0.7,
            'processing_efficiency': 0.6,
            'memory_utilization': 0.5,
            'decision_quality': self.metrics.get('accuracy', 0.5),
            'confidence_calibration': self.metrics.get('calibration', 0.5),
            'recommendations': [
                'Continue monitoring performance metrics',
                'Review recent decision patterns'
            ],
            'timestamp': datetime.now().isoformat()
        }
    
    def get_metacognitive_summary(self) -> Dict[str, Any]:
        """获取元认知摘要"""
        return {
            'monitor_id': self.monitor_id,
            'metrics': self.metrics.copy(),
            'performance_records': len(self.performance_history),
            'confidence_records': len(self.confidence_history),
            'strategies_evaluated': len(self.strategy_effectiveness),
            'best_strategy': self.get_best_strategy()
        }


class SelfReflection:
    """自我反思"""
    
    def __init__(self, reflection_id: str = 'default'):
        self.reflection_id = reflection_id
        self.reflection_history = []
        self.reflection_categories = {
            'performance': [],
            'decision_quality': [],
            'learning_progress': [],
            'emotional_regulation': []
        }
        
        # 反思触发条件
        self.reflection_triggers = {
            'performance_drop': 0.2,
            'failure_count': 3,
            'time_interval': timedelta(hours=1)
        }
        
        self.last_reflection_time = None
    
    def should_reflect(self, current_performance: Dict[str, Any]) -> bool:
        """判断是否应该进行反思"""
        # 检查时间间隔
        if self.last_reflection_time:
            time_since_last = datetime.now() - self.last_reflection_time
            if time_since_last < self.reflection_triggers['time_interval']:
                return False
        
        # 检查性能下降
        if self.reflection_history:
            last_performance = self.reflection_history[-1]['performance']
            current_accuracy = current_performance.get('accuracy', 0.5)
            last_accuracy = last_performance.get('accuracy', 0.5)
            
            if current_accuracy < last_accuracy - self.reflection_triggers['performance_drop']:
                return True
        
        # 检查失败次数
        if not current_performance.get('success', True):
            recent_failures = sum(
                1 for r in self.reflection_history[-10:]
                if not r['performance'].get('success', True)
            )
            
            if recent_failures >= self.reflection_triggers['failure_count']:
                return True
        
        return False
    
    def reflect(self, context: Dict[str, Any], performance: Dict[str, Any]) -> Dict[str, Any]:
        """进行自我反思"""
        reflection = {
            'timestamp': datetime.now(),
            'context': context,
            'performance': performance,
            'insights': [],
            'action_items': []
        }
        
        # 性能反思
        performance_insight = self._reflect_on_performance(performance)
        if performance_insight:
            reflection['insights'].append(performance_insight)
        
        # 决策质量反思
        decision_insight = self._reflect_on_decision_quality(context, performance)
        if decision_insight:
            reflection['insights'].append(decision_insight)
        
        # 学习进度反思
        learning_insight = self._reflect_on_learning_progress(context, performance)
        if learning_insight:
            reflection['insights'].append(learning_insight)
        
        # 情感调节反思
        emotion_insight = self._reflect_on_emotional_regulation(context, performance)
        if emotion_insight:
            reflection['insights'].append(emotion_insight)
        
        # 生成行动项
        action_items = self._generate_action_items(reflection['insights'])
        reflection['action_items'] = action_items
        
        # 记录反思
        self.reflection_history.append(reflection)
        self.last_reflection_time = datetime.now()
        
        # 分类反思
        self._categorize_reflection(reflection)
        
        return reflection
    
    def _reflect_on_performance(self, performance: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """反思性能"""
        accuracy = performance.get('accuracy', 0.5)
        efficiency = performance.get('efficiency', 0.5)
        
        if accuracy < 0.6:
            return {
                'category': 'performance',
                'type': 'low_accuracy',
                'severity': 'high',
                'description': f'准确率较低: {accuracy:.2%}',
                'suggestion': '需要改进决策准确性'
            }
        
        if efficiency < 0.6:
            return {
                'category': 'performance',
                'type': 'low_efficiency',
                'severity': 'medium',
                'description': f'效率较低: {efficiency:.2%}',
                'suggestion': '需要优化处理流程'
            }
        
        return None
    
    def _reflect_on_decision_quality(self, context: Dict[str, Any],
                                    performance: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """反思决策质量"""
        decision_time = context.get('decision_time', 0)
        information_used = context.get('information_used', [])
        
        # 检查决策时间
        if decision_time > 10:  # 超过10秒
            return {
                'category': 'decision_quality',
                'type': 'slow_decision',
                'severity': 'low',
                'description': f'决策时间过长: {decision_time}秒',
                'suggestion': '考虑简化决策流程'
            }
        
        # 检查信息使用
        if len(information_used) < 2:
            return {
                'category': 'decision_quality',
                'type': 'insufficient_information',
                'severity': 'medium',
                'description': f'使用的信息不足: {len(information_used)}条',
                'suggestion': '考虑更多相关信息'
            }
        
        return None
    
    def _reflect_on_learning_progress(self, context: Dict[str, Any],
                                    performance: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """反思学习进度"""
        learning_rate = performance.get('learning_rate', 0.0)
        recent_improvement = performance.get('recent_improvement', 0.0)
        
        if learning_rate < 0.1:
            return {
                'category': 'learning_progress',
                'type': 'slow_learning',
                'severity': 'medium',
                'description': f'学习速度较慢: {learning_rate:.3f}',
                'suggestion': '尝试不同的学习方法'
            }
        
        if recent_improvement < 0:
            return {
                'category': 'learning_progress',
                'type': 'performance_decline',
                'severity': 'high',
                'description': f'性能下降: {recent_improvement:.3f}',
                'suggestion': '分析性能下降原因'
            }
        
        return None
    
    def _reflect_on_emotional_regulation(self, context: Dict[str, Any],
                                        performance: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """反思情感调节"""
        emotional_stability = performance.get('emotional_stability', 0.5)
        stress_level = context.get('stress_level', 0.0)
        
        if emotional_stability < 0.5:
            return {
                'category': 'emotional_regulation',
                'type': 'low_stability',
                'severity': 'medium',
                'description': f'情感稳定性较低: {emotional_stability:.2f}',
                'suggestion': '加强情感调节能力'
            }
        
        if stress_level > 0.7:
            return {
                'category': 'emotional_regulation',
                'type': 'high_stress',
                'severity': 'high',
                'description': f'压力水平过高: {stress_level:.2f}',
                'suggestion': '实施压力管理策略'
            }
        
        return None
    
    def _generate_action_items(self, insights: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """生成行动项"""
        action_items = []
        
        for insight in insights:
            if insight.get('suggestion'):
                action_items.append({
                    'action': insight['suggestion'],
                    'priority': insight.get('severity', 'medium'),
                    'category': insight.get('category', 'general'),
                    'status': 'pending'
                })
        
        return action_items
    
    def _categorize_reflection(self, reflection: Dict[str, Any]):
        """分类反思"""
        for insight in reflection['insights']:
            category = insight.get('category', 'general')
            if category in self.reflection_categories:
                self.reflection_categories[category].append({
                    'timestamp': reflection['timestamp'],
                    'insight': insight
                })
    
    def get_reflection_summary(self) -> Dict[str, Any]:
        """获取反思摘要"""
        return {
            'reflection_id': self.reflection_id,
            'total_reflections': len(self.reflection_history),
            'reflections_by_category': {
                cat: len(refs) for cat, refs in self.reflection_categories.items()
            },
            'last_reflection': self.reflection_history[-1] if self.reflection_history else None,
            'pending_action_items': sum(
                len(r['action_items']) for r in self.reflection_history
            )
        }


class MetacognitiveService:
    """元认知服务类"""
    
    def __init__(self):
        self.db = BaseMySql()
        self.metacognitive_monitors = {}
        self.self_reflections = {}
        self.cognitive_biases = {}
        
        # 初始化认知偏差
        self._initialize_cognitive_biases()
    
    def _initialize_cognitive_biases(self):
        """初始化认知偏差"""
        bias_types = [
            ('confirmation_bias', '确认偏差', '倾向于寻找支持自己观点的证据'),
            ('anchoring_bias', '锚定偏差', '过度依赖初始信息'),
            ('availability_heuristic', '可得性启发式', '只考虑容易想到的选项'),
            ('sunk_cost_fallacy', '沉没成本谬误', '因为已投入成本而坚持错误决策')
        ]
        
        for bias_id, bias_type, description in bias_types:
            self.cognitive_biases[bias_id] = CognitiveBias(bias_id, bias_type, description)
    
    def get_metacognitive_monitor(self, robot_id: int,
                                   monitor_id: str = 'default') -> MetacognitiveMonitor:
        """获取或创建元认知监控器"""
        key = f"{robot_id}_{monitor_id}"
        if key not in self.metacognitive_monitors:
            self.metacognitive_monitors[key] = MetacognitiveMonitor(monitor_id)
        return self.metacognitive_monitors[key]
    
    def get_self_reflection(self, robot_id: int,
                            reflection_id: str = 'default') -> SelfReflection:
        """获取或创建自我反思"""
        key = f"{robot_id}_{reflection_id}"
        if key not in self.self_reflections:
            self.self_reflections[key] = SelfReflection(reflection_id)
        return self.self_reflections[key]
    
    def monitor_performance(self, robot_id: int, task_id: str,
                          performance: Dict[str, Any]) -> Dict[str, Any]:
        """监控表现"""
        monitor = self.get_metacognitive_monitor(robot_id)
        monitor.record_performance(task_id, performance)
        
        # 检查是否需要反思
        reflection = self.get_self_reflection(robot_id)
        if reflection.should_reflect(performance):
            context = {
                'task_id': task_id,
                'timestamp': datetime.now().isoformat()
            }
            reflection_result = reflection.reflect(context, performance)
            
            return {
                'performance_recorded': True,
                'reflection_triggered': True,
                'reflection_result': reflection_result
            }
        
        return {
            'performance_recorded': True,
            'reflection_triggered': False
        }
    
    def detect_and_correct_bias(self, robot_id: int, decision: Dict[str, Any],
                                 bias_id: str = 'auto') -> Dict[str, Any]:
        """检测和纠正偏差"""
        if bias_id == 'auto':
            # 自动检测所有偏差
            corrections = []
            for bias in self.cognitive_biases.values():
                correction = bias.correct(decision)
                if correction != decision:
                    corrections.append(correction)
            
            if corrections:
                return {
                    'bias_detected': True,
                    'corrections': corrections,
                    'final_decision': corrections[-1]
                }
            else:
                return {
                    'bias_detected': False,
                    'final_decision': decision
                }
        else:
            # 检测特定偏差
            if bias_id in self.cognitive_biases:
                bias = self.cognitive_biases[bias_id]
                corrected_decision = bias.correct(decision)
                
                return {
                    'bias_detected': corrected_decision != decision,
                    'bias_id': bias_id,
                    'final_decision': corrected_decision
                }
        
        return {
            'bias_detected': False,
            'final_decision': decision
        }
    
    def evaluate_strategy(self, robot_id: int, strategy_id: str,
                          effectiveness: float) -> Dict[str, Any]:
        """评估策略"""
        monitor = self.get_metacognitive_monitor(robot_id)
        monitor.evaluate_strategy(strategy_id, effectiveness)
        
        best_strategy = monitor.get_best_strategy()
        
        return {
            'strategy_evaluated': strategy_id,
            'effectiveness': effectiveness,
            'best_strategy': best_strategy[0] if best_strategy else None,
            'best_effectiveness': best_strategy[1] if best_strategy else None
        }
    
    def perform_self_reflection(self, robot_id: int, context: Dict[str, Any],
                               performance: Dict[str, Any]) -> Dict[str, Any]:
        """执行自我反思"""
        reflection = self.get_self_reflection(robot_id)
        reflection_result = reflection.reflect(context, performance)
        
        return {
            'reflection_performed': True,
            'reflection_result': reflection_result
        }
    
    def get_metacognitive_summary(self, robot_id: int) -> Dict[str, Any]:
        """获取元认知摘要"""
        monitor = self.get_metacognitive_monitor(robot_id)
        reflection = self.get_self_reflection(robot_id)
        
        return {
            'robot_id': robot_id,
            'metacognitive_monitor': monitor.get_metacognitive_summary(),
            'self_reflection': reflection.get_reflection_summary(),
            'cognitive_biases': {
                bias_id: bias.to_dict()
                for bias_id, bias in self.cognitive_biases.items()
            }
        }
    
    def get_metacognitive_capabilities(self) -> Dict[str, Any]:
        """获取元认知能力"""
        return {
            'performance_monitoring': True,
            'confidence_calibration': True,
            'strategy_evaluation': True,
            'self_reflection': True,
            'bias_detection': True,
            'bias_correction': True,
            'cognitive_biases': list(self.cognitive_biases.keys()),
            'reflection_categories': list(self.cognitive_biases.keys())
        }