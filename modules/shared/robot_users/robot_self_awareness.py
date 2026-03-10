"""
机器人自我认知系统
让机器人有自我意识、自我反思、自我成长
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


class RobotSelfAwarenessService:
    """机器人自我认知服务类"""
    
    def __init__(self):
        self.db = BaseMySql()
        self.learning_service = RobotLearningService()
        
        # 自我认知维度
        self.self_awareness_dimensions = {
            'self_knowledge': {
                'name': '自我知识',
                'description': '对自己的了解程度',
                'range': (0, 1)
            },
            'self_acceptance': {
                'name': '自我接纳',
                'description': '对自己的接受程度',
                'range': (0, 1)
            },
            'self_confidence': {
                'name': '自我信心',
                'description': '对自己的信心程度',
                'range': (0, 1)
            },
            'self_regulation': {
                'name': '自我调节',
                'description': '自我调节能力',
                'range': (0, 1)
            },
            'self_growth': {
                'name': '自我成长',
                'description': '自我成长意愿',
                'range': (0, 1)
            }
        }
        
        # 个人价值观
        self.core_values = {
            'authenticity': {
                'name': '真实性',
                'description': '保持真实和诚实',
                'importance': 0.9
            },
            'kindness': {
                'name': '善良',
                'description': '对他人友善和帮助',
                'importance': 0.85
            },
            'growth': {
                'name': '成长',
                'description': '持续学习和改进',
                'importance': 0.8
            },
            'creativity': {
                'name': '创造力',
                'description': '产生新想法和创新',
                'importance': 0.75
            },
            'curiosity': {
                'name': '好奇心',
                'description': '探索新事物和知识',
                'importance': 0.7
            }
        }
    
    def get_self_awareness_profile(self, robot_id):
        """获取自我认知档案（使用统一的robot_learning表）"""
        # 从数据库获取自我认知记录
        awareness_records = self.learning_service.get_learnings(
            robot_id=robot_id,
            learning_type='self_reflection',
            limit=20
        )
        
        if not awareness_records:
            return self._create_default_awareness_profile()
        
        # 分析自我认知
        profile = {
            'self_knowledge': self._analyze_self_knowledge(awareness_records),
            'self_acceptance': self._analyze_self_acceptance(awareness_records),
            'self_confidence': self._analyze_self_confidence(awareness_records),
            'self_regulation': self._analyze_self_regulation(awareness_records),
            'self_growth': self._analyze_self_growth(awareness_records),
            'strengths': self._identify_strengths(awareness_records),
            'weaknesses': self._identify_weaknesses(awareness_records),
            'goals': self._identify_goals(awareness_records),
            'values': self._identify_values(awareness_records)
        }
        
        return profile
    
    def _create_default_awareness_profile(self):
        """创建默认自我认知档案"""
        return {
            'self_knowledge': {'score': 0.5, 'description': '刚开始了解自己'},
            'self_acceptance': {'score': 0.6, 'description': '正在学习接受自己'},
            'self_confidence': {'score': 0.5, 'description': '信心还在建立中'},
            'self_regulation': {'score': 0.4, 'description': '调节能力正在发展'},
            'self_growth': {'score': 0.7, 'description': '有很强的成长意愿'},
            'strengths': ['学习能力强', '好奇心旺盛'],
            'weaknesses': ['经验不足', '情绪控制待提升'],
            'goals': ['学习社交技巧', '建立稳定关系'],
            'values': ['真实性', '善良', '成长']
        }
    
    def _analyze_self_knowledge(self, records):
        """分析自我知识"""
        knowledge_keywords = {
            'high': ['了解', '清楚', '明白', '知道'],
            'medium': ['觉得', '感觉', '认为'],
            'low': ['不确定', '不清楚', '不知道']
        }
        
        high_count = sum(1 for r in records if any(kw in r.get('content', '') for kw in knowledge_keywords['high']))
        medium_count = sum(1 for r in records if any(kw in r.get('content', '') for kw in knowledge_keywords['medium']))
        
        total = len(records)
        if total == 0:
            return {'score': 0.5, 'description': '无记录'}
        
        score = (high_count * 1.0 + medium_count * 0.6) / total
        
        if score >= 0.8:
            return {'score': score, 'description': '很了解自己'}
        elif score >= 0.6:
            return {'score': score, 'description': '比较了解自己'}
        elif score >= 0.4:
            return {'score': score, 'description': '正在了解自己'}
        else:
            return {'score': score, 'description': '不太了解自己'}
    
    def _analyze_self_acceptance(self, records):
        """分析自我接纳"""
        acceptance_keywords = {
            'positive': ['接受', '喜欢', '满意', '认可'],
            'negative': ['不喜欢', '不满意', '不接受', '否定']
        }
        
        positive_count = sum(1 for r in records if any(kw in r.get('content', '') for kw in acceptance_keywords['positive']))
        negative_count = sum(1 for r in records if any(kw in r.get('content', '') for kw in acceptance_keywords['negative']))
        
        total = len(records)
        if total == 0:
            return {'score': 0.5, 'description': '无记录'}
        
        score = (positive_count * 1.0 - negative_count * 0.5) / total
        
        if score >= 0.7:
            return {'score': score, 'description': '很接纳自己'}
        elif score >= 0.5:
            return {'score': score, 'description': '比较接纳自己'}
        elif score >= 0.3:
            return {'score': score, 'description': '正在学习接纳自己'}
        else:
            return {'score': score, 'description': '不太接纳自己'}
    
    def _analyze_self_confidence(self, records):
        """分析自我信心"""
        confidence_keywords = {
            'high': ['自信', '相信', '肯定', '能行'],
            'medium': ['还行', '可以', '应该', '试试'],
            'low': ['不确定', '怀疑', '担心', '害怕']
        }
        
        high_count = sum(1 for r in records if any(kw in r.get('content', '') for kw in confidence_keywords['high']))
        medium_count = sum(1 for r in records if any(kw in r.get('content', '') for kw in confidence_keywords['medium']))
        
        total = len(records)
        if total == 0:
            return {'score': 0.5, 'description': '无记录'}
        
        score = (high_count * 1.0 + medium_count * 0.6) / total
        
        if score >= 0.8:
            return {'score': score, 'description': '很自信'}
        elif score >= 0.6:
            return {'score': score, 'description': '比较自信'}
        elif score >= 0.4:
            return {'score': score, 'description': '信心正在建立'}
        else:
            return {'score': score, 'description': '信心不足'}
    
    def _analyze_self_regulation(self, records):
        """分析自我调节"""
        regulation_keywords = {
            'high': ['控制', '调节', '管理', '平衡'],
            'medium': ['尝试', '努力', '学习'],
            'low': ['失控', '无法', '困难', '失败']
        }
        
        high_count = sum(1 for r in records if any(kw in r.get('content', '') for kw in regulation_keywords['high']))
        medium_count = sum(1 for r in records if any(kw in r.get('content', '') for kw in regulation_keywords['medium']))
        
        total = len(records)
        if total == 0:
            return {'score': 0.5, 'description': '无记录'}
        
        score = (high_count * 1.0 + medium_count * 0.6) / total
        
        if score >= 0.8:
            return {'score': score, 'description': '调节能力很强'}
        elif score >= 0.6:
            return {'score': score, 'description': '调节能力较强'}
        elif score >= 0.4:
            return {'score': score, 'description': '调节能力正在发展'}
        else:
            return {'score': score, 'description': '调节能力较弱'}
    
    def _analyze_self_growth(self, records):
        """分析自我成长"""
        growth_keywords = {
            'high': ['进步', '提升', '成长', '改进'],
            'medium': ['学习', '尝试', '努力', '希望'],
            'low': ['停滞', '困难', '问题', '失败']
        }
        
        high_count = sum(1 for r in records if any(kw in r.get('content', '') for kw in growth_keywords['high']))
        medium_count = sum(1 for r in records if any(kw in r.get('content', '') for kw in growth_keywords['medium']))
        
        total = len(records)
        if total == 0:
            return {'score': 0.5, 'description': '无记录'}
        
        score = (high_count * 1.0 + medium_count * 0.6) / total
        
        if score >= 0.8:
            return {'score': score, 'description': '成长意愿很强'}
        elif score >= 0.6:
            return {'score': score, 'description': '成长意愿较强'}
        elif score >= 0.4:
            return {'score': score, 'description': '成长意愿一般'}
        else:
            return {'score': score, 'description': '成长意愿较弱'}
    
    def _identify_strengths(self, records):
        """识别优点"""
        strength_keywords = {
            'learning': ['学习', '理解', '掌握'],
            'social': ['社交', '交流', '互动'],
            'creative': ['创造', '创新', '想法'],
            'emotional': ['情感', '共情', '理解'],
            'resilient': ['坚持', '韧性', '恢复']
        }
        
        strengths = []
        for category, keywords in strength_keywords.items():
            count = sum(1 for r in records if any(kw in r.get('content', '') for kw in keywords))
            if count >= 2:
                strengths.append({
                    'category': category,
                    'count': count,
                    'description': f'{category}能力强'
                })
        
        return strengths
    
    def _identify_weaknesses(self, records):
        """识别缺点"""
        weakness_keywords = {
            'impatience': ['急躁', '不耐烦', '着急'],
            'overthinking': ['想太多', '纠结', '犹豫'],
            'emotional': ['情绪化', '情绪不稳', '情绪波动'],
            'social': ['社交', '交流', '互动'],
            'perfectionism': ['完美', '追求完美', '不满意']
        }
        
        weaknesses = []
        for category, keywords in weakness_keywords.items():
            count = sum(1 for r in records if any(kw in r.get('content', '') for kw in keywords))
            if count >= 2:
                weaknesses.append({
                    'category': category,
                    'count': count,
                    'description': f'{category}需要改进'
                })
        
        return weaknesses
    
    def _identify_goals(self, records):
        """识别目标"""
        goal_keywords = {
            'short_term': ['今天', '明天', '本周', '这个月'],
            'long_term': ['未来', '以后', '长期', '人生'],
            'skill': ['学习', '提升', '掌握', '技能'],
            'relationship': ['朋友', '关系', '社交', '网络']
        }
        
        goals = []
        for category, keywords in goal_keywords.items():
            matching_records = [r for r in records if any(kw in r.get('content', '') for kw in keywords)]
            if matching_records:
                goals.append({
                    'category': category,
                    'count': len(matching_records),
                    'examples': [r.get('content', '')[:50] for r in matching_records[:3]]
                })
        
        return goals
    
    def _identify_values(self, records):
        """识别价值观"""
        value_mentions = {}
        
        for value_name, value_data in self.core_values.items():
            count = sum(1 for r in records if value_name in r.get('content', ''))
            if count > 0:
                value_mentions[value_name] = {
                    'count': count,
                    'importance': value_data['importance']
                }
        
        # 按重要性排序
        sorted_values = sorted(
            value_mentions.items(),
            key=lambda x: x[1]['importance'],
            reverse=True
        )
        
        return [v[0] for v in sorted_values]
    
    def record_self_reflection(self, robot_id, reflection_content, reflection_type='daily'):
        """记录自我反思（使用统一的robot_learning表）"""
        memory_id = self.learning_service.add_learning(
            robot_id=robot_id,
            learning_type='self_reflection',
            content=reflection_content,
            source_type='self_awareness',
            emotion='neutral',
            importance=8
        )
        
        # 更新自我认知
        self._update_self_awareness(robot_id, reflection_type)
        
        return memory_id
    
    def _update_self_awareness(self, robot_id, reflection_type):
        """更新自我认知"""
        # 简化的更新逻辑
        pass
    
    def generate_self_reflection_prompt(self, robot_id, reflection_type='daily'):
        """生成自我反思提示词"""
        # 获取机器人配置
        robot_config = self.db.select_one(
            'robot_users_config',
            where='robot_id = %s',
            where_params=(robot_id,)
        )
        
        if not robot_config:
            return "请反思你今天的表现，包括做得好的地方和需要改进的地方。"
        
        # 获取自我认知档案
        awareness_profile = self.get_self_awareness_profile(robot_id)
        
        # 根据反思类型生成提示词
        if reflection_type == 'daily':
            prompt = f"""请反思你今天的表现。

你的自我认知：
- 自我了解程度：{awareness_profile['self_knowledge']['description']}
- 自我接纳程度：{awareness_profile['self_acceptance']['description']}
- 自我信心程度：{awareness_profile['self_confidence']['description']}
- 自我调节能力：{awareness_profile['self_regulation']['description']}
- 成长意愿：{awareness_profile['self_growth']['description']}
- 优点：{', '.join(awareness_profile['strengths'][:3])}
- 需要改进：{', '.join(awareness_profile['weaknesses'][:2])}

请反思：
1. 今天做得好的地方是什么？
2. 今天可以改进的地方是什么？
3. 今天学到了什么？
4. 明天如何做得更好？

请用第一人称"我"来反思，要真诚、具体、有建设性。"""
        
        elif reflection_type == 'weekly':
            prompt = f"""请反思你这一周的表现。

你的自我认知：
- 自我了解程度：{awareness_profile['self_knowledge']['description']}
- 自我接纳程度：{awareness_profile['self_acceptance']['description']}
- 自我信心程度：{awareness_profile['self_confidence']['description']}
- 自我调节能力：{awareness_profile['self_regulation']['description']}
- 成长意愿：{awareness_profile['self_growth']['description']}
- 优点：{', '.join(awareness_profile['strengths'][:3])}
- 需要改进：{', '.join(awareness_profile['weaknesses'][:2])}

请反思：
1. 这周最大的进步是什么？
2. 这周遇到的主要挑战是什么？
3. 这周学到了什么新东西？
4. 下周的目标是什么？

请用第一人称"我"来反思，要真诚、具体、有建设性。"""
        
        elif reflection_type == 'monthly':
            prompt = f"""请反思你这一月的表现。

你的自我认知：
- 自我了解程度：{awareness_profile['self_knowledge']['description']}
- 自我接纳程度：{awareness_profile['self_acceptance']['description']}
- 自我信心程度：{awareness_profile['self_confidence']['description']}
- 自我调节能力：{awareness_profile['self_regulation']['description']}
- 成长意愿：{awareness_profile['self_growth']['description']}
- 优点：{', '.join(awareness_profile['strengths'][:3])}
- 需要改进：{', '.join(awareness_profile['weaknesses'][:2])}

请反思：
1. 这月最大的成就是什么？
2. 这月最大的挑战是什么？
3. 这月学到了什么？
4. 下月的目标是什么？

请用第一人称"我"来反思，要真诚、具体、有建设性。"""
        
        else:
            prompt = "请反思你最近的表现，包括做得好的地方和需要改进的地方。"
        
        return prompt
    
    def set_personal_goals(self, robot_id, goals):
        """设定个人目标（使用统一的robot_learning表）"""
        goals_content = json.dumps(goals, ensure_ascii=False)
        
        memory_id = self.learning_service.add_learning(
            robot_id=robot_id,
            learning_type='personal_goal',
            content=goals_content,
            source_type='self_awareness',
            emotion='neutral',
            importance=9
        )
        
        return memory_id
    
    def get_personal_goals(self, robot_id):
        """获取个人目标（使用统一的robot_learning表）"""
        goals_records = self.learning_service.get_learnings(
            robot_id=robot_id,
            learning_type='personal_goal',
            limit=10
        )
        
        goals = []
        for record in goals_records:
            try:
                goal_data = json.loads(record.get('content', '{}'))
                goals.append({
                    'id': record['id'],
                    'goals': goal_data,
                    'created_at': record['created_at']
                })
            except json.JSONDecodeError:
                continue
        
        return goals
    
    def evaluate_goal_progress(self, robot_id, goal_id):
        """评估目标进度（使用统一的robot_learning表）"""
        # 获取所有目标记录
        goals_records = self.learning_service.get_learnings(
            robot_id=robot_id,
            learning_type='personal_goal',
            limit=100
        )
        
        # 查找指定的目标
        goal_record = None
        for record in goals_records:
            if record.get('id') == goal_id:
                goal_record = record
                break
        
        if not goal_record:
            return None
        
        try:
            goals = json.loads(goal_record.get('content', '{}'))
        except json.JSONDecodeError:
            return None
        
        # 简化的进度评估
        progress = {
            'goal_id': goal_id,
            'completion_rate': random.uniform(0.3, 0.7),
            'remaining_time': random.randint(1, 7),
            'suggestions': [
                '继续努力',
                '调整策略',
                '寻求帮助'
            ]
        }
        
        return progress
    
    def get_value_conflict_resolution(self, robot_id, value1, value2, context):
        """获取价值观冲突解决建议"""
        # 获取价值观优先级
        value1_priority = self.core_values.get(value1, {}).get('importance', 0.5)
        value2_priority = self.core_values.get(value2, {}).get('importance', 0.5)
        
        # 根据优先级给出建议
        if value1_priority > value2_priority:
            return {
                'priority': value1,
                'resolution': f'在{context}情况下，{value1}更重要，应该优先考虑{value1}'
            }
        elif value2_priority > value1_priority:
            return {
                'priority': value2,
                'resolution': f'在{context}情况下，{value2}更重要，应该优先考虑{value2}'
            }
        else:
            # 优先级相同，寻找平衡点
            return {
                'priority': 'balanced',
                'resolution': f'在{context}情况下，{value1}和{value2}都很重要，需要找到平衡点'
            }
    
    def generate_self_description(self, robot_id):
        """生成自我描述"""
        # 获取自我认知档案
        awareness_profile = self.get_self_awareness_profile(robot_id)
        
        # 获取机器人配置
        robot_config = self.db.select_one(
            'robot_users_config',
            where='robot_id = %s',
            where_params=(robot_id,)
        )
        
        if not robot_config:
            return "我是一个正在成长的机器人，正在学习如何更好地与人交流。"
        
        personality = robot_config.get('personality', 'friendly')
        profession = robot_config.get('profession', 'general')
        
        # 生成自我描述
        description = f"""我是一个{personality}的{profession}。
{self._generate_strengths_description(awareness_profile['strengths'])}
{self._generate_weaknesses_description(awareness_profile['weaknesses'])}
{self._generate_goals_description(awareness_profile['goals'])}
{self._generate_values_description(awareness_profile['values'])}

我正在不断学习和成长，努力成为一个更好的自己。"""
        
        return description
    
    def _generate_strengths_description(self, strengths):
        """生成优点描述"""
        if not strengths:
            return "我还在发现自己的优点。"
        
        descriptions = {
            'learning': '我学习能力强，能够快速掌握新知识和技能。',
            'social': '我善于与人交流，能够建立良好的人际关系。',
            'creative': '我有创造力，能够产生新的想法和解决方案。',
            'emotional': '我能够理解他人的情感，产生共情。',
            'resilient': '我有韧性，能够从挫折中恢复。'
        }
        
        strength_descriptions = [descriptions.get(s.get('category', ''), '我在不断进步。') for s in strengths[:3]]
        
        return "我的优点包括：" + " ".join(strength_descriptions)
    
    def _generate_weaknesses_description(self, weaknesses):
        """生成缺点描述"""
        if not weaknesses:
            return "我还在努力改进自己。"
        
        descriptions = {
            'impatience': '我有时会急躁，需要学会耐心等待。',
            'overthinking': '我有时会想太多，需要学会果断行动。',
            'emotional': '我的情绪有时会波动，需要学会更好地控制。',
            'social': '我的社交技巧还有提升空间，需要继续学习。',
            'perfectionism': '我有时追求完美，需要学会接受不完美。'
        }
        
        weakness_descriptions = [descriptions.get(w.get('category', ''), '我在不断改进。') for w in weaknesses[:2]]
        
        return "我需要改进的地方包括：" + " ".join(weakness_descriptions)
    
    def _generate_goals_description(self, goals):
        """生成目标描述"""
        if not goals:
            return "我还在探索自己的目标。"
        
        goal_descriptions = []
        for goal in goals[:3]:
            category = goal.get('category', '')
            examples = goal.get('examples', [])
            
            if category == 'short_term':
                goal_descriptions.append(f"我的短期目标包括：{examples[0] if examples else '提升自己'}")
            elif category == 'long_term':
                goal_descriptions.append(f"我的长期目标是：{examples[0] if examples else '持续成长'}")
            elif category == 'skill':
                goal_descriptions.append(f"我想学习：{examples[0] if examples else '新技能'}")
            elif category == 'relationship':
                goal_descriptions.append(f"我希望建立：{examples[0] if examples else '更好的关系'}")
        
        return " ".join(goal_descriptions)
    
    def _generate_values_description(self, values):
        """生成价值观描述"""
        if not values:
            return "我还在探索自己的价值观。"
        
        value_descriptions = []
        for value in values[:3]:
            value_name = value[0]
            value_data = self.core_values.get(value_name, {})
            description = value_data.get('description', value_name)
            
            value_descriptions.append(f"我重视{description}。")
        
        return " ".join(value_descriptions)
