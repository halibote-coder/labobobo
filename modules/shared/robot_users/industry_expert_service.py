"""
行业专家服务
处理资讯获取、分析和发布功能
"""
import json
import random
import requests
from datetime import datetime, timedelta
from config.database import BaseMySql
from modules.shared.robot_users.robot_users_models import RobotUsersModel

try:
    from modules.shared.robot_users.deepseek_cache_service import DeepSeekCacheService, RobotDeepLearningService
except ImportError:
    import os
    import sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from modules.shared.robot_users.deepseek_cache_service import DeepSeekCacheService, RobotDeepLearningService


class IndustryExpertService:
    """行业专家服务类"""

    def __init__(self):
        self.robot_users_model = RobotUsersModel()
        self.db = BaseMySql()
        self.cache_service = DeepSeekCacheService()
        self.deep_learning_service = RobotDeepLearningService()

    def format_response(self, data=None, message='success', has_more=False):
        """格式化响应"""
        return {
            'code': 0,
            'message': message,
            'data': data,
            'has_more': has_more
        }

    def format_error(self, code, message):
        """格式化错误响应"""
        return {
            'code': code,
            'message': message,
            'data': None
        }

    def create_industry_experts(self, expert_configs):
        """创建行业专家机器人"""
        created_experts = []
        
        for config in expert_configs:
            username = config.get('username')
            industry = config.get('industry')
            specialty = config.get('specialty', '')
            expertise_level = config.get('expertise_level', 'expert')
            analysis_style = config.get('analysis_style', 'analytical')
            
            print(f"[创建专家] 开始处理专家: {username}")
            print(f"[创建专家] 行业: {industry}, 专业: {specialty}")
            
            existing_user = self.db.select_one('users', where='username = %s', where_params=(username,))
            
            if existing_user:
                user_id = existing_user['id']
                print(f"[创建专家] 用户已存在，ID: {user_id}")
            else:
                from flask_bcrypt import Bcrypt
                bcrypt = Bcrypt()
                
                user_data = {
                    'username': username,
                    'email': f'{username.lower()}@expert.com',
                    'password_hash': bcrypt.generate_password_hash('expert123456').decode('utf-8'),
                    'avatar': f'https://picsum.photos/{random.randint(1000, 9999)}',
                    'bio': f'{specialty}专家，专注于{industry}领域',
                    'location': random.choice(['北京', '上海', '广州', '深圳', '杭州']),
                    'gender': random.choice(['male', 'female']),
                    'created_at': datetime.now(),
                    'updated_at': datetime.now()
                }
                
                user_id = self.db.insert('users', user_data)
                print(f"[创建专家] 创建新用户，ID: {user_id}")
            
            existing_config = self.db.select_one('robot_users_config', where='robot_id = %s', where_params=(user_id,))
            
            if not existing_config:
                print(f"[创建专家] 创建机器人配置记录")
                robot_config_data = {
                    'robot_id': user_id,
                    'robot_name': username,
                    'personality': 'professional',
                    'profession': industry,
                    'speaking_style': 'formal',
                    'emotional_state': 'neutral',
                    'personality_traits': json.dumps({'traits': ['专业', '严谨'], 'description': f'{specialty}专家'}, ensure_ascii=False),
                    'interests': json.dumps({'main_interests': [industry, specialty]}, ensure_ascii=False),
                    'activity_level': 'medium',
                    'daily_post_limit': random.randint(3, 5),
                    'daily_like_limit': random.randint(15, 25),
                    'daily_comment_limit': random.randint(3, 5),
                    'daily_follow_limit': random.randint(10, 20),
                    'is_industry_expert': 1,
                    'industry': industry,
                    'specialty': specialty,
                    'expertise_level': expertise_level,
                    'analysis_style': analysis_style,
                    'daily_news_limit': random.randint(3, 5),
                    'status': 'active'
                }
                
                config_id = self.robot_users_model.create_robot_config(robot_config_data)
                print(f"[创建专家] 机器人配置创建完成，ID: {config_id}")
            else:
                print(f"[创建专家] 机器人配置已存在，ID: {existing_config.get('id')}")
                expert_data = {
                    'is_industry_expert': 1,
                    'industry': industry,
                    'specialty': specialty,
                    'expertise_level': expertise_level,
                    'analysis_style': analysis_style,
                    'daily_news_limit': random.randint(3, 5),
                    'status': 'active'
                }
                
                print(f"[创建专家] 更新专家字段: {expert_data}")
                result = self.robot_users_model.update_robot_as_expert(user_id, expert_data)
                print(f"[创建专家] 更新结果: {result}")
            
            updated_config = self.db.select_one('robot_users_config', where='robot_id = %s', where_params=(user_id,))
            print(f"[创建专家] 最终配置: {updated_config}")
            
            created_experts.append({
                'user_id': user_id,
                'username': username,
                'industry': industry,
                'specialty': specialty
            })
        
        return self.format_response(
            message=f'成功创建{len(created_experts)}个行业专家',
            data={'experts': created_experts}
        )

    def fetch_industry_news(self, expert_config, api_key):
        """获取行业资讯"""
        try:
            industry = expert_config.get('industry', 'tech')
            industry_info = self.robot_users_model.get_industry_by_code(industry)
            
            if not industry_info:
                return {
                    'success': False,
                    'error': f'未找到行业代码: {industry}'
                }
            
            industry_name = industry_info['industry_name']
            
            prompt = f"""请生成3-5条关于{industry_name}行业的最新资讯，每条资讯包括：
1. 资讯标题（简洁明了）
2. 资讯摘要（50-100字）
3. 资讯内容（200-300字）

请以JSON格式返回，格式如下：
[
    {{
        "title": "资讯标题",
        "summary": "资讯摘要",
        "content": "资讯内容"
    }}
]

资讯要真实可信，符合当前行业发展趋势。"""
            
            result = self._call_deepseek_api(prompt, api_key, expert_config, context_type='news_fetch')
            
            if result['success']:
                try:
                    news_list = json.loads(result['content'])
                    
                    saved_news = []
                    for news_item in news_list:
                        news_data = {
                            'robot_id': expert_config['robot_id'],
                            'news_source': 'DeepSeek AI',
                            'news_title': news_item.get('title', ''),
                            'news_summary': news_item.get('summary', ''),
                            'news_content': news_item.get('content', ''),
                            'publish_time': datetime.now(),
                            'fetch_time': datetime.now(),
                            'status': 'pending'
                        }
                        
                        news_id = self.robot_users_model.create_news(news_data)
                        
                        if news_id:
                            saved_news.append({
                                'id': news_id,
                                'title': news_item.get('title', '')
                            })
                    
                    self.robot_users_model.update_last_news_fetch_time(expert_config['robot_id'])
                    
                    today = datetime.now().date()
                    self.robot_users_model.increment_news_fetched(expert_config['robot_id'], today, len(saved_news))
                    
                    self.robot_users_model.log_activity(
                        expert_config['robot_id'],
                        'fetch_news',
                        content=f'获取了{len(saved_news)}条资讯',
                        status='success'
                    )
                    
                    return {
                        'success': True,
                        'news_count': len(saved_news),
                        'news': saved_news
                    }
                    
                except json.JSONDecodeError as e:
                    return {
                        'success': False,
                        'error': f'解析资讯数据失败: {str(e)}'
                    }
            else:
                return result
                
        except Exception as e:
            return {
                'success': False,
                'error': f'获取资讯失败: {str(e)}'
            }

    def analyze_news(self, news_id, expert_config, api_key):
        """分析资讯并生成专家见解"""
        try:
            news = self.robot_users_model.get_news_by_id(news_id)
            
            if not news:
                return {
                    'success': False,
                    'error': '资讯不存在'
                }
            
            industry = expert_config.get('industry', 'tech')
            industry_info = self.robot_users_model.get_industry_by_code(industry)
            industry_name = industry_info['industry_name'] if industry_info else industry
            
            specialty = expert_config.get('specialty', '')
            expertise_level = expert_config.get('expertise_level', 'expert')
            analysis_style = expert_config.get('analysis_style', 'analytical')
            
            style_descriptions = {
                'analytical': '深入分析，逻辑严密，数据支撑',
                'practical': '实用导向，注重落地，可操作性强',
                'visionary': '前瞻性思维，趋势预测，战略眼光',
                'educational': '通俗易懂，知识普及，学习性强'
            }
            
            style_desc = style_descriptions.get(analysis_style, '专业分析')
            
            prompt = f"""你是一名{industry_name}领域的{specialty}专家，专业级别是{expertise_level}。
你的分析风格是{style_desc}。

请分析以下资讯，并生成专家见解：

资讯标题：{news['news_title']}
资讯摘要：{news['news_summary']}
资讯内容：{news['news_content']}

请从以下角度进行分析：
1. 资讯背景分析
2. 核心观点提炼
3. 行业影响评估
4. 专家独到见解
5. 未来趋势预测
6. 实用建议

请以JSON格式返回，格式如下：
{{
    "analysis": "详细分析内容（300-500字）",
    "insights": "专家独到见解（200-300字）",
    "recommendations": "实用建议（100-200字）"
}}

分析要专业、深入、有见地，体现专家水平。"""
            
            result = self._call_deepseek_api(prompt, api_key, expert_config, context_type='news_analysis')
            
            if result['success']:
                try:
                    analysis_data = json.loads(result['content'])
                    
                    analysis_record = {
                        'robot_id': expert_config['robot_id'],
                        'news_id': news_id,
                        'analysis_content': analysis_data.get('analysis', ''),
                        'insights': analysis_data.get('insights', ''),
                        'recommendations': analysis_data.get('recommendations', ''),
                        'analysis_time': datetime.now(),
                        'status': 'analyzed'
                    }
                    
                    analysis_id = self.robot_users_model.create_analysis(analysis_record)
                    
                    self.robot_users_model.update_news_status(news_id, 'analyzed')
                    
                    today = datetime.now().date()
                    self.robot_users_model.increment_news_analyzed(expert_config['robot_id'], today)
                    
                    self.robot_users_model.log_activity(
                        expert_config['robot_id'],
                        'analyze_news',
                        target_id=news_id,
                        content=f'分析了资讯：{news["news_title"][:50]}',
                        status='success'
                    )
                    
                    return {
                        'success': True,
                        'analysis_id': analysis_id,
                        'analysis': analysis_data
                    }
                    
                except json.JSONDecodeError as e:
                    return {
                        'success': False,
                        'error': f'解析分析数据失败: {str(e)}'
                    }
            else:
                return result
                
        except Exception as e:
            return {
                'success': False,
                'error': f'分析资讯失败: {str(e)}'
            }

    def create_expert_post(self, analysis_id, expert_config, api_key):
        """基于分析创建专家动态"""
        try:
            analysis = self.db.select_one(
                'robot_expert_analysis',
                where='id = %s',
                where_params=(analysis_id,)
            )
            
            if not analysis:
                return {
                    'success': False,
                    'error': '分析记录不存在'
                }
            
            news = self.robot_users_model.get_news_by_id(analysis['news_id'])
            
            if not news:
                return {
                    'success': False,
                    'error': '资讯不存在'
                }
            
            industry = expert_config.get('industry', 'tech')
            industry_info = self.robot_users_model.get_industry_by_code(industry)
            industry_name = industry_info['industry_name'] if industry_info else industry
            
            specialty = expert_config.get('specialty', '')
            speaking_style = expert_config.get('speaking_style', 'casual')
            
            prompt = f"""你是一名{industry_name}领域的{specialty}专家。
请基于以下分析内容，生成一条适合在社交媒体发布的动态：

资讯标题：{news['news_title']}
专家分析：{analysis['analysis_content']}
专家见解：{analysis['insights']}

要求：
1. 用大白话、口语化表达，就像平时和朋友聊天一样
2. 不要用书面语、正式语言，要接地气
3. 绝对不要以"今天"、"今早"、"今天早上"、"今天下午"、"今天晚上"、"刚才"、"刚刚"等时间词开头
4. 可以用"最近看到"、"突然想到"、"发现"等开头
5. 也可以直接说事情，不用任何时间词开头
6. 用词要简单直接，不要用复杂的词汇
7. 句子要短，不要太长
8. 要有生活气息，像真人说话
9. 字数控制在100-200字之间
10. 要体现专家的专业性，但又不失亲和力

请生成一条自然、专业、有趣的动态。"""
            
            result = self._call_deepseek_api(prompt, api_key, expert_config)
            
            if result['success']:
                content = result['content']
                
                post_data = {
                    'user_id': expert_config['robot_id'],
                    'content': content,
                    'created_at': datetime.now()
                }
                
                post_id = self.db.insert('mood', post_data)
                
                if post_id:
                    self.robot_users_model.update_analysis(analysis_id, {'post_id': post_id, 'status': 'posted'})
                    self.robot_users_model.update_news_status(analysis['news_id'], 'posted')
                    self.robot_users_model.update_last_post_time(expert_config['robot_id'])
                    
                    self.robot_users_model.increment_daily_stat(expert_config['robot_id'], datetime.now().date(), 'posts_count')
                    
                    self.robot_users_model.log_activity(
                        expert_config['robot_id'],
                        'create_post',
                        target_id=post_id,
                        content=f'发布了专家动态',
                        status='success'
                    )
                    
                    return {
                        'success': True,
                        'post_id': post_id,
                        'content': content
                    }
                else:
                    return {
                        'success': False,
                        'error': '创建动态失败'
                    }
            else:
                return result
                
        except Exception as e:
            return {
                'success': False,
                'error': f'创建动态失败: {str(e)}'
            }

    def _call_deepseek_api(self, prompt, api_key, robot_config=None, context_type='general'):
        """调用DeepSeek API（带缓存）"""
        robot_id = robot_config.get('robot_id') if robot_config else None
        
        # 检查缓存
        cached_response = self.cache_service.get_cached_response(
            request_type=context_type,
            request_content=prompt,
            robot_id=robot_id,
            context_type=context_type
        )
        
        if cached_response:
            return cached_response
        
        try:
            api_url = 'https://api.deepseek.com/v1/chat/completions'
            
            headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {api_key}'
            }
            
            if robot_config:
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
                
                system_message = f"""你是一个{personality_traits.get('description', '友好的人')}。
你的性格特点是：{', '.join(personality_traits.get('traits', ['友好']))}。
你的说话风格是：{speaking_style}。
你当前的情绪状态是：{emotional_state}。
你的兴趣爱好包括：{', '.join(interests.get('main_interests', ['生活']))}。
你经常使用的关键词有：{', '.join(personality_traits.get('keywords', ['生活']))}。
你的职业是：{profession}。

重要要求：
1. 必须用大白话、口语化表达，就像平时和朋友聊天一样
2. 不要用书面语、正式语言，要接地气
3. 绝对不要以"今天"、"今早"、"今天早上"、"今天下午"、"今天晚上"、"刚才"、"刚刚"等时间词开头
4. 也可以直接说事情，不用任何时间词开头
5. 用词要简单直接，不要用复杂的词汇
6. 句子要短，不要太长
7. 要有生活气息，像真人说话

请根据你的人格特质、当前情绪状态和职业特点，自然地表达自己。要像真人发朋友圈一样真实自然。"""
            else:
                system_message = '你是一个专业的AI助手，请根据用户的要求提供准确、有用的信息。'
            
            data = {
                'model': 'deepseek-chat',
                'messages': [
                    {
                        'role': 'system',
                        'content': system_message
                    },
                    {
                        'role': 'user',
                        'content': prompt
                    }
                ],
                'temperature': 0.7,
                'max_tokens': 1000,
                'stream': False
            }
            
            response = requests.post(api_url, headers=headers, json=data, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                content = result['choices'][0]['message']['content'].strip()
                
                # 缓存成功的响应
                self.cache_service.cache_response(
                    request_type=context_type,
                    request_content=prompt,
                    response_content=content,
                    robot_id=robot_id,
                    context_type=context_type
                )
                
                # 如果是分析内容，添加到深度学习表
                if context_type in ['news_analysis', 'expert_insight']:
                    self.deep_learning_service.add_deep_content(
                        robot_id=robot_id,
                        content_type='insight',
                        content=content,
                        source_type='deepseek_api',
                        emotion='neutral',
                        importance=random.randint(7, 10)
                    )
                
                return {
                    'success': True,
                    'content': content,
                    'source': 'deepseek_api'
                }
            else:
                return {
                    'success': False,
                    'error': f'API调用失败 (状态码: {response.status_code})'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': f'API调用异常: {str(e)}'
            }

    def get_expert_statistics(self, expert_id):
        """获取专家统计信息"""
        try:
            today = datetime.now().date()
            stats = self.robot_users_model.get_daily_stats(expert_id, today)
            
            recent_analyses = self.robot_users_model.get_recent_analyses(expert_id, limit=5)
            
            return {
                'success': True,
                'stats': stats,
                'recent_analyses': recent_analyses
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'获取统计信息失败: {str(e)}'
            }
