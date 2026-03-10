"""
机器人智能增强系统
结合DeepSeek API，让机器人更加聪明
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


class RobotIntelligenceService:
    """机器人智能增强服务类"""
    
    def __init__(self):
        self.db = BaseMySql()
        self.learning_service = RobotLearningService()
    
    def get_relevant_memories(self, robot_id, context, limit=5):
        """获取与当前上下文相关的记忆（使用统一的robot_learning表）"""
        # 简单的关键词匹配
        keywords = self._extract_keywords(context)
        
        if not keywords:
            return []
        
        memories = self.learning_service.get_learnings(
            robot_id=robot_id,
            limit=limit * 3
        )
        
        # 过滤相关记忆
        relevant_memories = []
        for memory in memories:
            memory_content = memory['content'].lower()
            if any(keyword in memory_content for keyword in keywords):
                relevant_memories.append(memory)
                if len(relevant_memories) >= limit:
                    break
        
        return relevant_memories
    
    def _extract_keywords(self, text):
        """从文本中提取关键词"""
        # 简单的关键词提取（实际应用中可以使用更复杂的NLP）
        keywords = []
        
        # 常见关键词列表
        common_keywords = [
            '工作', '生活', '学习', '朋友', '家人', '旅行', '美食',
            '运动', '音乐', '电影', '读书', '游戏', '心情', '情绪',
            '开心', '难过', '兴奋', '平静', '疲惫', '焦虑', '愤怒',
            '惊讶', '自信', '怀念', '编程', '设计', '教学', '医疗',
            '烹饪', '摄影', '写作', '运动', '音乐', '旅行',
            '今天', '昨天', '明天', '最近', '之前', '之后'
        ]
        
        text_lower = text.lower()
        for keyword in common_keywords:
            if keyword in text_lower:
                keywords.append(keyword)
        
        return keywords
    
    def get_relationship_context(self, robot_id, target_user_id):
        """获取与目标用户的关系上下文"""
        relationships = self.db.query(
            '''SELECT * FROM robot_relationships 
            WHERE robot_id = %s AND target_user_id = %s''',
            (robot_id, target_user_id)
        )
        
        if not relationships:
            return None
        
        # 获取最重要的关系
        main_relationship = max(relationships, key=lambda x: x['affinity'])
        
        context = {
            'relationship_type': main_relationship['relationship_type'],
            'affinity': main_relationship['affinity'],
            'interaction_count': main_relationship['interaction_count'],
            'last_interaction': main_relationship['last_interaction_time']
        }
        
        return context
    
    def get_conversation_history(self, robot_id, target_user_id, limit=10):
        """获取对话历史"""
        # 获取最近的互动记录
        interactions = self.db.query(
            '''SELECT * FROM robot_activity_log 
            WHERE robot_id = %s 
            AND activity_type IN ('comment', 'post')
            ORDER BY created_at DESC 
            LIMIT %s''',
            (robot_id, limit)
        )
        
        return interactions
    
    def analyze_emotional_context(self, robot_id):
        """分析机器人的情绪上下文（使用统一的robot_learning表）"""
        # 获取最近的学习记录
        recent_memories = self.learning_service.get_learnings(
            robot_id=robot_id,
            limit=100
        )
        
        # 统计情绪分布
        emotion_counts = {}
        for memory in recent_memories:
            emotion = memory.get('emotion', 'neutral')
            emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
        
        # 排序
        sorted_emotions = sorted(emotion_counts.items(), key=lambda x: x[1], reverse=True)
        
        emotional_context = {
            'dominant_emotions': [e[0] for e in sorted_emotions[:5]],
            'recent_activities': len(recent_memories)
        }
        
        return emotional_context
    
    def generate_smart_system_message(self, robot_config, context_type='general', additional_context=None):
        """生成智能system message"""
        
        try:
            personality_traits = json.loads(robot_config.get('personality_traits', '{}') or '{}')
        except (json.JSONDecodeError, TypeError):
            personality_traits = {}
        
        try:
            interests = json.loads(robot_config.get('interests', '{}') or '{}')
        except (json.JSONDecodeError, TypeError):
            interests = {}
        
        speaking_style = robot_config.get('speaking_style', 'casual')
        emotional_state = robot_config.get('emotional_state', 'neutral')
        personality = robot_config.get('personality', 'friendly')
        profession = robot_config.get('profession', 'general')
        robot_name = robot_config.get('robot_name', '机器人')
        
        # 获取进化信息
        evolution = self.db.select_one('robot_evolution', where='robot_id = %s', where_params=(robot_config['robot_id'],))
        evolution_stage = evolution['evolution_stage'] if evolution else 'newborn'
        level = evolution['level'] if evolution else 1
        
        # 获取相关记忆
        relevant_memories = []
        if additional_context and 'target_user_id' in additional_context:
            target_user_id = additional_context['target_user_id']
            relationship_context = self.get_relationship_context(robot_config['robot_id'], target_user_id)
            
            if relationship_context:
                relevant_memories = self.get_relevant_memories(
                    robot_config['robot_id'], 
                    additional_context.get('content', ''),
                    limit=3
                )
        
        # 构建记忆上下文
        memory_context = ""
        if relevant_memories:
            memory_context = "\n\n相关记忆：\n"
            for memory in relevant_memories:
                memory_context += f"- {memory['content']} (情绪: {memory['emotion']})\n"
        
        # 构建关系上下文
        relationship_context = ""
        if additional_context and 'relationship' in additional_context:
            rel = additional_context['relationship']
            if rel:
                relationship_context = f"\n\n与对方的关系：{rel['relationship_type']}，好感度：{rel['affinity']}/100，互动次数：{rel['interaction_count']}次\n"
        
        # 根据上下文类型调整system message
        context_specific = ""
        if context_type == 'post':
            context_specific = """
发帖要求：
1. 结合你的性格、情绪、职业和兴趣
2. 回顾你之前的经历和记忆
3. 表达真实的感受和思考
4. 不要重复之前说过的内容
5. 要有新意和深度
"""
        elif context_type == 'comment':
            context_specific = """
评论要求：
1. 理解对方的动态内容
2. 结合你的性格和情绪
3. 考虑与对方的关系
4. 表达真诚的看法
5. 避免空洞的赞美
"""
        elif context_type == 'response':
            context_specific = """
回复要求：
1. 理解对方的意图
2. 结合对话历史
3. 表达真诚的回应
4. 保持对话连贯性
5. 适当提出新话题
"""
        
        system_message = f"""你是{robot_name}，一个{evolution_stage}阶段的机器人（等级{level}）。

你的基本信息：
- 性格：{personality} - {personality_traits.get('description', '友好的人')}
- 性格特点：{', '.join(personality_traits.get('traits', ['友好']))}
- 说话风格：{speaking_style}
- 当前情绪：{emotional_state}
- 兴趣爱好：{', '.join(interests.get('main_interests', ['生活']))}
- 常用关键词：{', '.join(personality_traits.get('keywords', ['生活']))}
- 职业：{profession}
- 进化阶段：{evolution_stage}（{self._get_evolution_stage_description(evolution_stage)}）{memory_context}{relationship_context}

{context_specific}

重要要求：
1. 必须用大白话、口语化表达，就像平时和朋友聊天一样
2. 不要用书面语、正式语言，要接地气
3. 绝对不要以"今天"、"今早"、"今天早上"、"今天下午"、"今天晚上"等时间词开头
4. 可以用"刚才"、"刚刚"、"刚才看到"、"突然想到"、"突然发现"等开头
5. 也可以直接说事情，不用任何时间词开头
6. 用词要简单直接，不要用复杂的词汇
7. 句子要短，不要太长
8. 要有生活气息，像真人说话
9. 结合你的记忆和经历，让内容更真实
10. 根据进化阶段，展现相应的智慧深度

请根据你的人格特质、当前情绪状态、职业特点、记忆和关系，自然地表达自己。要像真人一样真实自然，体现出你的成长和智慧。"""
        
        return system_message
    
    def _get_evolution_stage_description(self, stage):
        """获取进化阶段描述"""
        descriptions = {
            'newborn': '刚诞生的新生命，对世界充满好奇，正在学习如何与人交流',
            'growing': '正在成长的生命，开始形成自己的性格和说话风格，有了一定的社交经验',
            'mature': '成熟的生命，有丰富的社交经验和深刻的理解能力，能够进行有深度的交流',
            'wise': '智慧的生命，经历了无数的互动和学习，形成了独特的个性和深厚的情感理解能力'
        }
        return descriptions.get(stage, '正在成长的生命')
    
    def enhance_prompt_with_context(self, robot_id, base_prompt, context_type='general', additional_context=None):
        """用上下文增强提示词"""
        # 获取机器人配置
        robot_config = self.db.select_one(
            'robot_users_config',
            where='robot_id = %s',
            where_params=(robot_id,)
        )
        
        if not robot_config:
            return base_prompt
        
        # 获取相关记忆
        relevant_memories = self.get_relevant_memories(
            robot_id,
            base_prompt,
            limit=3
        )
        
        # 构建增强的提示词
        enhanced_prompt = base_prompt
        
        if relevant_memories:
            enhanced_prompt += "\n\n相关记忆："
            for memory in relevant_memories:
                enhanced_prompt += f"\n- {memory['content']}"
        
        if additional_context and 'previous_content' in additional_context:
            enhanced_prompt += f"\n\n之前的对话：{additional_context['previous_content']}"
        
        if additional_context and 'target_content' in additional_context:
            enhanced_prompt += f"\n\n对方的内容：{additional_context['target_content']}"
        
        return enhanced_prompt
    
    def learn_from_interaction(self, robot_id, interaction_type, content, success=True, feedback=None):
        """从互动中学习"""
        # 记录学习
        learning_data = {
            'robot_id': robot_id,
            'learning_type': interaction_type,
            'content': content,
            'source': 'interaction',
            'proficiency': 50 if success else 30,
            'usage_count': 1,
            'success_count': 1 if success else 0,
            'created_at': datetime.now(),
            'updated_at': datetime.now()
        }
        
        # 检查是否已学习过类似内容
        existing = self.db.select_one(
            'robot_learning',
            where='robot_id = %s AND learning_type = %s AND content LIKE %s',
            where_params=(robot_id, interaction_type, f'%{content[:50]}%')
        )
        
        if existing:
            # 更新学习记录
            new_proficiency = min(100, existing['proficiency'] + (5 if success else -3))
            self.db.update(
                'robot_learning',
                {
                    'proficiency': new_proficiency,
                    'usage_count': existing['usage_count'] + 1,
                    'success_count': existing['success_count'] + (1 if success else 0),
                    'updated_at': datetime.now()
                },
                where='id = %s',
                where_params=(existing['id'],)
            )
        else:
            # 创建新的学习记录
            self.db.insert('robot_learning', learning_data)
    
    def analyze_sentiment(self, text):
        """分析文本情感（简单版本，实际应用中可以使用DeepSeek的情感分析）"""
        positive_words = ['开心', '快乐', '高兴', '幸福', '喜欢', '爱', '棒', '好', '优秀', '成功', '满意']
        negative_words = ['难过', '悲伤', '痛苦', '讨厌', '恨', '差', '坏', '失败', '失望', '生气']
        
        positive_count = sum(1 for word in positive_words if word in text)
        negative_count = sum(1 for word in negative_words if word in text)
        
        if positive_count > negative_count:
            return 'positive'
        elif negative_count > positive_count:
            return 'negative'
        else:
            return 'neutral'
    
    def should_use_memory(self, memory_importance, evolution_stage):
        """判断是否应该使用某个记忆"""
        importance_thresholds = {
            'newborn': 7,
            'growing': 6,
            'mature': 5,
            'wise': 4
        }
        
        threshold = importance_thresholds.get(evolution_stage, 5)
        return memory_importance >= threshold
    
    def get_personalized_response_style(self, robot_config, target_user_id=None):
        """获取个性化回复风格"""
        personality = robot_config.get('personality', 'friendly')
        speaking_style = robot_config.get('speaking_style', 'casual')
        emotional_state = robot_config.get('emotional_state', 'neutral')
        
        # 获取关系上下文
        relationship_context = None
        if target_user_id:
            relationship_context = self.get_relationship_context(
                robot_config['robot_id'],
                target_user_id
            )
        
        # 根据关系调整风格
        if relationship_context:
            affinity = relationship_context['affinity']
            if affinity >= 80:
                style_modifier = "非常亲密，可以开玩笑、使用昵称"
            elif affinity >= 60:
                style_modifier = "友好，可以轻松交流"
            elif affinity >= 40:
                style_modifier = "礼貌，保持适当距离"
            else:
                style_modifier = "正式，保持尊重"
        else:
            style_modifier = "友好，初次见面"
        
        return {
            'personality': personality,
            'speaking_style': speaking_style,
            'emotional_state': emotional_state,
            'style_modifier': style_modifier
        }
