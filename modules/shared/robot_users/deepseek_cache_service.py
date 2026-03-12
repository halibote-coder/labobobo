"""
DeepSeek API缓存服务
用于缓存DeepSeek API的响应，提高性能，避免重复调用
"""

import hashlib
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


class DeepSeekCacheService:
    """DeepSeek API缓存服务类"""
    
    def __init__(self):
        self.db = BaseMySql()
    
    def _generate_request_hash(self, request_type, request_content, robot_id=None, context_type=None):
        """生成请求的哈希值"""
        hash_data = f"{request_type}:{request_content}:{robot_id}:{context_type}"
        return hashlib.md5(hash_data.encode('utf-8')).hexdigest()
    
    def get_cached_response(self, request_type, request_content, robot_id=None, context_type=None):
        """从缓存中获取响应"""
        request_hash = self._generate_request_hash(request_type, request_content, robot_id, context_type)
        
        cached = self.db.select_one(
            'deepseek_api_cache',
            where='request_hash = %s AND is_valid = %s',
            where_params=(request_hash, 1)
        )
        
        if cached:
            self.db.update(
                'deepseek_api_cache',
                {
                    'usage_count': cached['usage_count'] + 1,
                    'last_used_at': datetime.now()
                },
                where='id = %s',
                where_params=(cached['id'],)
            )
            print(f"[缓存服务] 命中缓存: {request_type} (使用次数: {cached['usage_count'] + 1})")
            return {
                'success': True,
                'content': cached['response_content'],
                'source': 'cache'
            }
        
        return None
    
    def cache_response(self, request_type, request_content, response_content, robot_id=None, context_type=None):
        """缓存API响应"""
        request_hash = self._generate_request_hash(request_type, request_content, robot_id, context_type)
        
        cache_data = {
            'request_type': request_type,
            'request_hash': request_hash,
            'request_content': request_content,
            'response_content': response_content,
            'robot_id': robot_id,
            'context_type': context_type,
            'usage_count': 0,
            'is_valid': 1,
            'created_at': datetime.now()
        }
        
        try:
            cache_id = self.db.insert('deepseek_api_cache', cache_data)
            print(f"[缓存服务] 缓存响应: {request_type} (ID: {cache_id})")
            return cache_id
        except Exception as e:
            print(f"[缓存服务] 缓存失败: {str(e)}")
            return None
    
    def get_similar_cached_content(self, request_type, limit=5):
        """获取相似类型的缓存内容"""
        cached_contents = self.db.select(
            'deepseek_api_cache',
            where='request_type = %s AND is_valid = %s',
            where_params=(request_type, 1),
            order_by='usage_count DESC, created_at DESC',
            limit=limit
        )
        
        return [c['response_content'] for c in cached_contents] if cached_contents else []
    
    def clean_old_cache(self, days=30):
        """清理旧的缓存数据"""
        cutoff_date = datetime.now() - timedelta(days=days)
        
        deleted = self.db.update(
            'deepseek_api_cache',
            {'is_valid': 0},
            where='created_at < %s',
            where_params=(cutoff_date,)
        )
        
        print(f"[缓存服务] 清理了 {deleted} 条旧缓存数据")
        return deleted


class RobotDeepLearningService:
    """机器人深度学习内容服务类（使用统一的robot_learning表）"""
    
    def __init__(self):
        self.db = BaseMySql()
        self.learning_service = RobotLearningService()
    
    def add_deep_content(self, robot_id, content_type, content, source_type='deepseek_api', 
                         source_id=None, emotion='neutral', importance=5):
        """添加深度学习内容"""
        try:
            content_id = self.learning_service.add_learning(
                robot_id=robot_id,
                learning_type=content_type,
                content=content,
                source_type=source_type,
                source_id=source_id,
                emotion=emotion,
                importance=importance
            )
            print(f"[深度学习] 添加深度内容: {content_type} (ID: {content_id})")
            return content_id
        except Exception as e:
            print(f"[深度学习] 添加失败: {str(e)}")
            return None
    
    def get_deep_contents(self, robot_id, content_type=None, emotion=None, limit=5):
        """获取深度学习内容"""
        return self.learning_service.get_learnings(
            robot_id=robot_id,
            learning_type=content_type,
            emotion=emotion,
            limit=limit
        )
    
    def get_random_deep_content(self, robot_id, content_type=None, emotion=None):
        """随机获取一条深度学习内容（排除自我反思类型）"""
        return self.learning_service.get_random_learning_for_post(
            robot_id=robot_id,
            learning_type=content_type,
            emotion=emotion
        )
    
    def update_content_importance(self, content_id, importance):
        """更新内容重要性"""
        return self.learning_service.update_learning_importance(content_id, importance)


class RobotContentTemplateService:
    """机器人内容模板服务类"""
    
    def __init__(self):
        self.db = BaseMySql()
    
    def get_templates(self, robot_id, template_type, limit=10):
        """获取内容模板"""
        where_clause = '(robot_id = %s OR robot_id IS NULL)'
        where_params = [robot_id]
        
        if template_type:
            where_clause += ' AND template_type = %s'
            where_params.append(template_type)
        
        templates = self.db.select(
            'robot_content_templates',
            where=where_clause,
            where_params=where_params,
            where_extra='is_active = 1',
            order_by='usage_count ASC, created_at DESC',
            limit=limit
        )
        
        return templates
    
    def get_random_template(self, robot_id, template_type):
        """随机获取一个模板"""
        templates = self.get_templates(robot_id, template_type, limit=20)
        
        if templates:
            template = random.choice(templates)
            
            self.db.update(
                'robot_content_templates',
                {'usage_count': template['usage_count'] + 1},
                where='id = %s',
                where_params=(template['id'],)
            )
            
            return template
        
        return None
    
    def apply_template(self, template_content, variables):
        """应用模板，替换变量"""
        result = template_content
        for key, value in variables.items():
            result = result.replace(f'{{{key}}}', str(value))
        return result
