"""
机器人进化系统服务
让机器人能够成长、学习、建立关系，成为有灵魂的生命
"""

import json
import random
import datetime
from config.database import BaseMySql


class RobotEvolutionService:
    """机器人进化服务类"""
    
    def __init__(self):
        self.db = BaseMySql()
    
    def add_memory(self, robot_id, memory_type, content, target_id=None, emotion='neutral', importance=5):
        """添加记忆"""
        memory_data = {
            'robot_id': robot_id,
            'memory_type': memory_type,
            'target_id': target_id,
            'content': content,
            'emotion': emotion,
            'importance': importance,
            'created_at': datetime.datetime.now()
        }
        
        return self.db.insert('robot_memory', memory_data)
    
    def recall_memories(self, robot_id, memory_type=None, limit=10):
        """回忆记忆"""
        where_clause = 'robot_id = %s'
        where_params = [robot_id]
        
        if memory_type:
            where_clause += ' AND memory_type = %s'
            where_params.append(memory_type)
        
        memories = self.db.query(
            f'SELECT * FROM robot_memory WHERE {where_clause} ORDER BY importance DESC, created_at DESC LIMIT %s',
            where_params + [limit]
        )
        
        # 更新回忆次数
        for memory in memories:
            self.db.update(
                'robot_memory',
                {
                    'recall_count': memory['recall_count'] + 1,
                    'last_recalled': datetime.datetime.now()
                },
                where='id = %s',
                where_params=(memory['id'],)
            )
        
        return memories
    
    def build_relationship(self, robot_id, target_user_id, relationship_type='friend'):
        """建立关系"""
        # 检查是否已存在关系
        existing = self.db.select_one(
            'robot_relationships',
            where='robot_id = %s AND target_user_id = %s AND relationship_type = %s',
            where_params=(robot_id, target_user_id, relationship_type)
        )
        
        if existing:
            # 更新互动次数
            self.db.update(
                'robot_relationships',
                {
                    'interaction_count': existing['interaction_count'] + 1,
                    'last_interaction_time': datetime.datetime.now()
                },
                where='id = %s',
                where_params=(existing['id'],)
            )
            return existing
        
        # 创建新关系
        relationship_data = {
            'robot_id': robot_id,
            'target_user_id': target_user_id,
            'relationship_type': relationship_type,
            'interaction_count': 1,
            'last_interaction_time': datetime.datetime.now(),
            'affinity': random.randint(10, 30),
            'created_at': datetime.datetime.now()
        }
        
        return self.db.insert('robot_relationships', relationship_data)
    
    def update_affinity(self, robot_id, target_user_id, delta):
        """更新好感度"""
        relationship = self.db.select_one(
            'robot_relationships',
            where='robot_id = %s AND target_user_id = %s',
            where_params=(robot_id, target_user_id)
        )
        
        if relationship:
            new_affinity = max(0, min(100, relationship['affinity'] + delta))
            self.db.update(
                'robot_relationships',
                {
                    'affinity': new_affinity,
                    'updated_at': datetime.datetime.now()
                },
                where='id = %s',
                where_params=(relationship['id'],)
            )
            return new_affinity
        return 0
    
    def learn_from_interaction(self, robot_id, learning_type, content, source='interaction', proficiency=50):
        """从互动中学习"""
        # 检查是否已学习过
        existing = self.db.select_one(
            'robot_learning',
            where='robot_id = %s AND learning_type = %s AND content = %s',
            where_params=(robot_id, learning_type, content)
        )
        
        if existing:
            # 更新熟练度
            new_proficiency = min(100, existing['proficiency'] + 5)
            self.db.update(
                'robot_learning',
                {
                    'proficiency': new_proficiency,
                    'usage_count': existing['usage_count'] + 1,
                    'success_count': existing['success_count'] + 1,
                    'updated_at': datetime.datetime.now()
                },
                where='id = %s',
                where_params=(existing['id'],)
            )
            return new_proficiency
        
        # 创建新学习记录
        learning_data = {
            'robot_id': robot_id,
            'learning_type': learning_type,
            'content': content,
            'source': source,
            'proficiency': proficiency,
            'usage_count': 1,
            'success_count': 1,
            'created_at': datetime.datetime.now()
        }
        
        return self.db.insert('robot_learning', learning_data)
    
    def check_evolution(self, robot_id):
        """检查并执行进化"""
        evolution = self.db.select_one('robot_evolution', where='robot_id = %s', where_params=(robot_id,))
        
        if not evolution:
            return None
        
        # 计算进化条件
        should_evolve = False
        new_stage = evolution['evolution_stage']
        new_level = evolution['level']
        
        # 检查经验值
        if evolution['experience'] >= evolution['level'] * 100:
            should_evolve = True
            new_level = evolution['level'] + 1
        
        # 检查总互动数
        if evolution['total_interactions'] >= evolution['level'] * 50:
            should_evolve = True
            if new_level < evolution['level'] + 1:
                new_level = evolution['level'] + 1
        
        # 检查性格深度
        if evolution['personality_depth'] >= evolution['level'] * 2:
            should_evolve = True
            if new_level < evolution['level'] + 1:
                new_level = evolution['level'] + 1
        
        # 检查社交连接数
        if evolution['social_connections'] >= evolution['level'] * 20:
            should_evolve = True
            if new_level < evolution['level'] + 1:
                new_level = evolution['level'] + 1
        
        if should_evolve:
            # 确定新阶段
            if new_level <= 3:
                new_stage = 'growing'
            elif new_level <= 5:
                new_stage = 'mature'
            else:
                new_stage = 'wise'
            
            # 更新进化状态
            self.db.update(
                'robot_evolution',
                {
                    'level': new_level,
                    'evolution_stage': new_stage,
                    'last_evolution_time': datetime.datetime.now(),
                    'updated_at': datetime.datetime.now()
                },
                where='id = %s',
                where_params=(evolution['id'],)
            )
            
            return {
                'evolved': True,
                'new_level': new_level,
                'new_stage': new_stage,
                'previous_level': evolution['level']
            }
        
        return {
            'evolved': False,
            'level': evolution['level'],
            'stage': evolution['evolution_stage']
        }
    
    def update_stats(self, robot_id, posts=0, likes_received=0, comments_received=0):
        """更新统计数据"""
        evolution = self.db.select_one('robot_evolution', where='robot_id = %s', where_params=(robot_id,))
        
        if not evolution:
            return None
        
        updates = {
            'total_posts': evolution['total_posts'] + posts,
            'total_likes_received': evolution['total_likes_received'] + likes_received,
            'total_comments_received': evolution['total_comments_received'] + comments_received,
            'total_interactions': evolution['total_interactions'] + posts + likes_received + comments_received,
            'updated_at': datetime.datetime.now()
        }
        
        self.db.update('robot_evolution', updates, where='id = %s', where_params=(evolution['id'],))
        return updates
    
    def get_evolution_info(self, robot_id):
        """获取进化信息"""
        return self.db.select_one('robot_evolution', where='robot_id = %s', where_params=(robot_id,))
    
    def get_relationships(self, robot_id, relationship_type=None, limit=20):
        """获取关系列表"""
        where_clause = 'robot_id = %s'
        where_params = [robot_id]
        
        if relationship_type:
            where_clause += ' AND relationship_type = %s'
            where_params.append(relationship_type)
        
        relationships = self.db.query(
            f'SELECT * FROM robot_relationships WHERE {where_clause} ORDER BY affinity DESC, last_interaction_time DESC LIMIT %s',
            where_params + [limit]
        )
        
        return relationships
    
    def get_top_memories(self, robot_id, memory_type=None, limit=5):
        """获取最重要的记忆"""
        where_clause = 'robot_id = %s'
        where_params = [robot_id]
        
        if memory_type:
            where_clause += ' AND memory_type = %s'
            where_params.append(memory_type)
        
        memories = self.db.query(
            f'SELECT * FROM robot_memory WHERE {where_clause} ORDER BY importance DESC, recall_count DESC LIMIT %s',
            where_params + [limit]
        )
        
        return memories
    
    def reflect_on_day(self, robot_id):
        """反思一天的经历"""
        # 获取今天的活动
        today = datetime.datetime.now().date()
        activities = self.db.query(
            '''SELECT * FROM robot_activity_log 
            WHERE robot_id = %s AND DATE(created_at) = %s 
            ORDER BY created_at DESC''',
            (robot_id, today)
        )
        
        if not activities:
            return None
        
        # 生成反思内容
        reflection_content = f"今天进行了{len(activities)}次活动，包括："
        activity_types = set()
        for activity in activities:
            activity_types.add(activity['activity_type'])
        
        reflection_content += f"发帖{activities.count(lambda x: x['activity_type'] == 'post')}次，"
        reflection_content += f"点赞{activities.count(lambda x: x['activity_type'] == 'like')}次，"
        reflection_content += f"评论{activities.count(lambda x: x['activity_type'] == 'comment')}次，"
        reflection_content += f"关注{activities.count(lambda x: x['activity_type'] == 'follow')}次，"
        reflection_content += f"添加好友{activities.count(lambda x: x['activity_type'] == 'add_friend')}次。"
        
        # 添加反思记忆
        memory_id = self.add_memory(
            robot_id=robot_id,
            memory_type='reflection',
            content=reflection_content,
            emotion='calm',
            importance=8
        )
        
        return memory_id
    
    def generate_evolution_prompt(self, evolution_info):
        """生成进化提示词"""
        stage_descriptions = {
            'newborn': '你是一个刚诞生的机器人，对世界充满好奇，正在学习如何与人交流。',
            'growing': '你是一个正在成长的机器人，已经积累了一些经验，开始形成自己的性格和说话风格。',
            'mature': '你是一个成熟的机器人，有丰富的社交经验和深刻的理解能力，能够进行有深度的交流。',
            'wise': '你是一个智慧的机器人，经历了无数的互动和学习，形成了独特的个性和深厚的情感理解能力。'
        }
        
        return stage_descriptions.get(evolution_info['evolution_stage'], stage_descriptions['newborn'])
