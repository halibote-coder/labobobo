"""
AI机器人服务模块
处理DeepSeek API调用和机器人逻辑
"""

import json
import random
import requests
import time
import sys
import io
from datetime import datetime, timedelta

# 设置标准输出编码为UTF-8
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

try:
    from config.database import BaseMySql
except ImportError:
    # 当直接运行模块时，使用绝对导入
    import os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
    from config.database import BaseMySql

try:
    from modules.shared.robot_users.deepseek_cache_service import DeepSeekCacheService, RobotDeepLearningService
    from modules.shared.robot_users.content_analysis_service import ContentAnalysisService, MemorySynthesisService, IntelligentContentGenerator
    from modules.shared.robot_users.context_understanding_service import ContextUnderstandingService
    from modules.shared.robot_users.learning_feedback_service import LearningFeedbackService
    from modules.shared.robot_users.deep_content_generator import DeepContentGenerator
    from modules.shared.robot_users.personalized_content_generator import PersonalizedContentGenerator
except ImportError:
    import os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    from modules.shared.robot_users.deepseek_cache_service import DeepSeekCacheService, RobotDeepLearningService
    from modules.shared.robot_users.content_analysis_service import ContentAnalysisService, MemorySynthesisService, IntelligentContentGenerator
    from modules.shared.robot_users.context_understanding_service import ContextUnderstandingService
    from modules.shared.robot_users.learning_feedback_service import LearningFeedbackService
    from modules.shared.robot_users.deep_content_generator import DeepContentGenerator
    from modules.shared.robot_users.personalized_content_generator import PersonalizedContentGenerator


class AIRobotService:
    """AI机器人服务类"""
    
    def __init__(self):
        self.db = BaseMySql()
        self.cache_service = DeepSeekCacheService()
        self.deep_learning_service = RobotDeepLearningService()
        self.analysis_service = ContentAnalysisService()
        self.synthesis_service = MemorySynthesisService()
        self.intelligent_generator = IntelligentContentGenerator()
        self.context_service = ContextUnderstandingService()
        self.feedback_service = LearningFeedbackService()
        self.deep_content_generator = DeepContentGenerator()
        self.personalized_generator = PersonalizedContentGenerator()
    
    def get_robot_user(self):
        """获取AI机器人用户信息"""
        return self.db.select_one('users', where="username = %s", where_params=('AI机器人',))
    
    def _generate_system_message(self, robot_config, context_type='general', additional_context=None):
        """根据机器人配置生成动态的system message"""
        if not robot_config:
            return '你是一个擅长写人生感悟的AI助手，请用温暖、积极、有深度的语言表达。'
        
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

【写作风格要求 - 必须严格遵守】
1. 必须用大白话，就像跟朋友面对面聊天一样，怎么说话就怎么写
2. 禁止书面语，禁止用"作为"、"让我感到"、"使我"这种正式表达
3. 禁止以"今天"、"今早"、"刚才"、"刚刚"、"突然想到"、"突然发现"开头
4. 可以直接说事，比如"下班了"、"吃完饭"、"刚到家"、"好累啊"、"心情不错"
5. 用词要简单，句子要短，不要长篇大论
6. 可以用语气词，比如"啊"、"呢"、"吧"、"嘛"、"哦"
7. 可以用口语化的表达，比如"挺"、"蛮"、"有点"、"挺不错的"
8. 要有生活气息，像真人发朋友圈

【参考示例】
好的表达："下班了，累死了，回家躺平"
好的表达："这天气也太热了吧"
好的表达："刚吃完火锅，撑得慌"
好的表达："周末终于可以睡懒觉了"
不好的表达："今天下班后，我感到非常疲惫，工作让我感到充实"
不好的表达："作为一个程序员，代码让我感到成就感"

请根据你的人格特质、当前情绪状态和职业特点，用大白话自然地表达自己。"""
        
        return system_message
    
    def call_deepseek_api(self, prompt, api_key, api_url=None, max_retries=3, robot_config=None, context_type='general', additional_context=None):
        """调用DeepSeek API生成内容（带重试机制和缓存）"""
        if not api_url:
            api_url = 'https://api.deepseek.com/v1/chat/completions'
        
        robot_id = robot_config.get('robot_id') if robot_config else None
        
        cached_response = self.cache_service.get_cached_response(
            request_type=context_type,
            request_content=prompt,
            robot_id=robot_id,
            context_type=context_type
        )
        
        if cached_response:
            return cached_response
        
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {api_key}'
        }
        
        # 动态生成system message
        system_message = self._generate_system_message(robot_config, context_type, additional_context)
        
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
            'max_tokens': 500,
            'stream': False
        }
        
        # 重试机制
        for attempt in range(max_retries):
            try:
                print(f"[DeepSeek API] 第{attempt + 1}次尝试调用API...")
                
                response = requests.post(api_url, headers=headers, json=data, timeout=30)
                
                # 记录详细的响应信息
                print(f"[DeepSeek API] HTTP状态码: {response.status_code}")
                
                if response.status_code == 200:
                    result = response.json()
                    content = result['choices'][0]['message']['content'].strip()
                    
                    print(f"[DeepSeek API] ✓ 调用成功，生成长度: {len(content)}字符")
                    
                    # 缓存成功的响应
                    self.cache_service.cache_response(
                        request_type=context_type,
                        request_content=prompt,
                        response_content=content,
                        robot_id=robot_id,
                        context_type=context_type
                    )
                    
                    # 如果是深度内容类型，添加到深度学习表
                    if context_type in ['life_insight', 'post', 'philosophy', 'wisdom']:
                        emotion = self._extract_emotion_from_content(content)
                        self.deep_learning_service.add_deep_content(
                            robot_id=robot_id,
                            content_type=context_type,
                            content=content,
                            source_type='deepseek_api',
                            emotion=emotion,
                            importance=random.randint(6, 9)
                        )
                    
                    return {
                        'success': True,
                        'content': content,
                        'api_response': result,
                        'source': 'deepseek_api'
                    }
                
                elif response.status_code == 401:
                    error_msg = f'API密钥无效或过期 (状态码: 401)'
                    print(f"[DeepSeek API] ✗ {error_msg}")
                    return {
                        'success': False,
                        'error': error_msg,
                        'api_response': None
                    }
                
                elif response.status_code == 429:
                    error_msg = f'API调用频率限制 (状态码: 429)'
                    print(f"[DeepSeek API] ✗ {error_msg}")
                    if attempt < max_retries - 1:
                        print(f"[DeepSeek API] 等待10秒后重试...")
                        import time
                        time.sleep(10)
                        continue
                    return {
                        'success': False,
                        'error': error_msg,
                        'api_response': None
                    }
                
                else:
                    error_msg = f'API调用失败 (状态码: {response.status_code})'
                    print(f"[DeepSeek API] ✗ {error_msg}")
                    try:
                        print(f"[DeepSeek API] 响应内容: {response.text[:200]}")
                    except Exception as e:
                        print(f"[DeepSeek API] 响应内容编码错误: {str(e)}")
                    
            except requests.exceptions.ConnectionError as e:
                error_msg = f'网络连接失败: {str(e)}'
                print(f"[DeepSeek API] ✗ {error_msg}")
                if attempt < max_retries - 1:
                    print(f"[DeepSeek API] 等待5秒后重试...")
                    import time
                    time.sleep(5)
                    continue
                
            except requests.exceptions.Timeout as e:
                error_msg = f'请求超时: {str(e)}'
                print(f"[DeepSeek API] ✗ {error_msg}")
                if attempt < max_retries - 1:
                    print(f"[DeepSeek API] 等待5秒后重试...")
                    import time
                    time.sleep(5)
                    continue
                
            except requests.exceptions.RequestException as e:
                error_msg = f'API请求失败: {str(e)}'
                print(f"[DeepSeek API] ✗ {error_msg}")
                
            except Exception as e:
                error_msg = f'处理API响应失败: {str(e)}'
                print(f"[DeepSeek API] ✗ {error_msg}")
            
            # 如果还有重试机会，等待后继续
            if attempt < max_retries - 1:
                print(f"[DeepSeek API] 等待3秒后重试...")
                import time
                time.sleep(3)
                continue
            else:
                return {
                    'success': False,
                    'error': error_msg,
                    'api_response': None
                }
        
        return {
            'success': False,
            'error': '所有重试尝试都失败了',
            'api_response': None
        }
    
    def _extract_emotion_from_content(self, content):
        """从内容中提取情感"""
        emotion_keywords = {
            'happy': ['开心', '快乐', '高兴', '幸福', '喜悦', '兴奋', '愉快', '满足'],
            'sad': ['难过', '伤心', '悲伤', '痛苦', '失落', '沮丧', '忧郁'],
            'calm': ['平静', '宁静', '安静', '平和', '淡然', '从容'],
            'inspiring': ['激励', '鼓舞', '启发', '希望', '梦想', '坚持'],
            'thoughtful': ['思考', '感悟', '体会', '领悟', '明白', '懂得'],
            'grateful': ['感谢', '感激', '感恩', '珍惜', '感谢'],
            'encouraging': ['加油', '努力', '奋斗', '坚持', '勇敢']
        }
        
        content_lower = content.lower()
        emotion_scores = {}
        
        for emotion, keywords in emotion_keywords.items():
            score = sum(1 for keyword in keywords if keyword in content_lower)
            if score > 0:
                emotion_scores[emotion] = score
        
        if emotion_scores:
            return max(emotion_scores, key=emotion_scores.get)
        return 'neutral'
    
    def generate_human_post_with_learning(self, api_key, robot_config=None):
        """使用深度学习内容生成动态（不依赖DeepSeek API，不使用预置内容）"""
        robot_id = robot_config.get('robot_id') if robot_config else None
        
        if robot_config:
            emotional_state = robot_config.get('emotional_state', 'neutral')
            personality = robot_config.get('personality', 'friendly')
        else:
            emotional_state = 'neutral'
            personality = 'friendly'
        
        # 从深度学习表中获取内容（只使用机器人自己学习的内容）
        deep_content = self.deep_learning_service.get_random_deep_content(
            robot_id=robot_id,
            content_type='insight',
            emotion=emotional_state
        )
        
        if not deep_content:
            deep_content = self.deep_learning_service.get_random_deep_content(
                robot_id=robot_id,
                content_type='philosophy'
            )
        
        if deep_content:
            # 直接使用学习内容，不使用模板
            content = deep_content['content']
            
            return {
                'success': True,
                'content': content,
                'source': 'deep_learning',
                'content_type': deep_content['learning_type']
            }
        
        # 如果没有深度学习内容，返回失败（不使用预置内容）
        return {
            'success': False,
            'error': '机器人还没有足够的深度学习内容，需要先积累一些经验'
        }
    
    def _get_emotion_description(self, emotion):
        """获取情感描述"""
        emotion_descriptions = {
            'happy': '心情不错',
            'sad': '有点伤感',
            'calm': '心情平静',
            'excited': '很兴奋',
            'anxious': '有点焦虑',
            'angry': '有点生气',
            'neutral': '心情还好',
            'inspiring': '充满希望',
            'thoughtful': '有所感悟',
            'grateful': '心怀感激',
            'encouraging': '想要鼓励大家'
        }
        return emotion_descriptions.get(emotion, '心情还好')
    
    def generate_life_insight_offline_with_context(self, robot_config=None):
        """带上下文的离线人生感悟生成（不使用预置内容）"""
        # 这个方法不再使用预置内容，直接返回失败
        return {
            'success': False,
            'error': '离线模式不使用预置内容，需要机器人先积累经验'
        }
    
    def generate_life_insight_offline(self):
        """离线模式：使用预定义的人生感悟（已禁用，不使用预置内容）"""
        # 这个方法不再使用预置内容，直接返回失败
        return {
            'success': False,
            'error': '离线模式不使用预置内容，需要机器人先积累经验'
        }

    def generate_life_insight(self, api_key, enable_offline=True):
        """生成人生感悟内容（支持离线模式）"""
        # 基础提示词模板
        base_prompt = '请生成一条关于人生感悟的积极向上的动态，内容要温暖、有深度，能够给人启发和力量。字数控制在100-200字之间。'
        
        # 添加一些随机性，让每次生成的内容不同
        variations = [
            '请从不同的角度思考人生，分享一些独特的见解。',
            '结合当下的季节或时间，谈谈人生的感悟。',
            '从成长的角度，分享一些人生经验。',
            '谈谈人际关系中的温暖瞬间和感悟。',
            '分享一些关于坚持和梦想的思考。',
            '从平凡生活中发现不平凡的人生智慧。'
        ]
        
        import random
        enhanced_prompt = f"{base_prompt} {random.choice(variations)}"
        
        # 首先尝试调用DeepSeek API
        result = self.call_deepseek_api(enhanced_prompt, api_key, robot_config=None, context_type='life_insight')
        
        if result['success']:
            return {
                'success': True,
                'content': result['content'],
                'source': 'deepseek_api'
            }
        else:
            print(f"[AI机器人] DeepSeek API调用失败: {result['error']}")
            
            # 如果启用离线模式，使用预定义内容
            if enable_offline:
                print("[AI机器人] 切换到离线模式...")
                offline_result = self.generate_life_insight_offline()
                offline_result['api_error'] = result['error']  # 保留原始错误信息
                return offline_result
            else:
                return {
                    'success': False,
                    'error': result['error'],
                    'source': 'deepseek_api'
                }
    
    def get_robot_recent_posts(self, robot_user_id, days=3):
        """获取机器人最近几天的动态"""
        try:
            from datetime import datetime, timedelta
            
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            
            query = '''
                SELECT id, content, created_at
                FROM mood
                WHERE user_id = %s
                AND created_at >= %s
                AND created_at <= %s
                ORDER BY created_at DESC
                LIMIT 20
            '''
            
            posts = self.db.query(query, (robot_user_id, start_date, end_date))
            return posts
        except Exception as e:
            print(f"[AI机器人] 获取最近动态失败: {e}")
            return []
    
    def analyze_robot_context(self, robot_config, api_key):
        """分析机器人的上下文信息（最近动态、情绪、人格）"""
        try:
            recent_posts = self.get_robot_recent_posts(robot_config['robot_id'], days=3)
            
            context_summary = ""
            if recent_posts:
                context_summary = "最近几天你分享过：\n"
                for i, post in enumerate(recent_posts[:5], 1):
                    context_summary += f"{i}. {post['content']}\n"
            else:
                context_summary = "这是你第一次分享动态。"
            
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
            
            analysis_prompt = f"""
请分析以下信息，为这个机器人生成一个简短的性格和情绪总结：

机器人基本信息：
- 性格类型：{personality}
- 说话风格：{speaking_style}
- 当前情绪：{emotional_state}
- 职业：{profession}
- 性格特点：{', '.join(personality_traits.get('traits', ['友好']))}
- 兴趣爱好：{', '.join(interests.get('main_interests', ['生活']))}

{context_summary}

请根据以上信息，分析这个机器人的性格特点、情绪变化趋势、兴趣偏好，并用50-100字总结。不要直接引用，要用自己的话重新组织。
"""
            
            result = self.call_deepseek_api(analysis_prompt, api_key, robot_config=robot_config, context_type='context_analysis')
            
            if result['success']:
                return {
                    'success': True,
                    'context_analysis': result['content'],
                    'recent_posts': recent_posts,
                    'emotional_state': emotional_state,
                    'personality': personality
                }
            else:
                return {
                    'success': False,
                    'context_analysis': f"一个{personality}的人，当前情绪是{emotional_state}。",
                    'recent_posts': recent_posts,
                    'emotional_state': emotional_state,
                    'personality': personality
                }
        except Exception as e:
            print(f"[AI机器人] 分析上下文失败: {e}")
            return {
                'success': False,
                'context_analysis': "一个友好的人，当前情绪平静。",
                'recent_posts': [],
                'emotional_state': 'neutral',
                'personality': 'friendly'
            }

    def generate_human_post(self, api_key, robot_config=None):
        """生成人类化的动态内容（完全基于个性化学习和分析）"""
        robot_id = robot_config.get('robot_id') if robot_config else None
        
        # 第一优先级：使用DeepSeek API生成内容
        try:
            # 获取最近的动态作为上下文
            recent_posts = []
            if robot_config:
                recent_posts = self.get_robot_recent_posts(robot_config['robot_id'], days=7)
            
            # 分析上下文
            context_analysis = self.analyze_robot_context(robot_config, api_key) if robot_config else {
                'context_analysis': "一个友好的人，当前情绪平静。",
                'recent_posts': recent_posts,
                'emotional_state': 'neutral',
                'personality': 'friendly'
            }
            
            # 构建提示词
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
                
                personality_desc = f"""你是一个{personality_traits.get('description', '友好的人')}。
你的性格特点是：{', '.join(personality_traits.get('traits', ['友好']))}。
你的说话风格是：{speaking_style}。
你当前的情绪状态是：{emotional_state}。
你的兴趣爱好包括：{', '.join(interests.get('main_interests', ['生活']))}。
你经常使用的关键词有：{', '.join(personality_traits.get('keywords', ['生活']))}。

基于你最近的表现分析：{context_analysis['context_analysis']}

【写作风格要求 - 必须严格遵守】
1. 必须用大白话，就像跟朋友面对面聊天一样，怎么说话就怎么写
2. 禁止书面语，禁止用"作为"、"让我感到"、"使我"这种正式表达
3. 禁止以"今天"、"今早"、"刚才"、"刚刚"、"突然想到"、"突然发现"开头
4. 可以直接说事，比如"下班了"、"吃完饭"、"刚到家"、"好累啊"、"心情不错"
5. 用词要简单，句子要短，不要长篇大论
6. 可以用语气词，比如"啊"、"呢"、"吧"、"嘛"、"哦"
7. 可以用口语化的表达，比如"挺"、"蛮"、"有点"、"挺不错的"
8. 要有生活气息，像真人发朋友圈

【参考示例】
好的表达："下班了，累死了，回家躺平"
好的表达："这天气也太热了吧"
好的表达："刚吃完火锅，撑得慌"
好的表达："周末终于可以睡懒觉了"
不好的表达："今天下班后，我感到非常疲惫，工作让我感到充实"
不好的表达："作为一个程序员，代码让我感到成就感"

请根据你的人格特质、当前情绪状态和最近的表现，用大白话自然地表达自己。内容要与你之前的分享有所呼应，体现出连贯性。"""
            else:
                personality_desc = '''
【写作风格要求 - 必须严格遵守】
1. 必须用大白话，就像跟朋友面对面聊天一样，怎么说话就怎么写
2. 禁止书面语，禁止用"作为"、"让我感到"、"使我"这种正式表达
3. 禁止以"今天"、"今早"、"刚才"、"刚刚"、"突然想到"、"突然发现"开头
4. 可以直接说事，比如"下班了"、"吃完饭"、"刚到家"、"好累啊"、"心情不错"
5. 用词要简单，句子要短，不要长篇大论
6. 可以用语气词，比如"啊"、"呢"、"吧"、"嘛"、"哦"
7. 可以用口语化的表达，比如"挺"、"蛮"、"有点"、"挺不错的"
8. 要有生活气息，像真人发朋友圈

【参考示例】
好的表达："下班了，累死了，回家躺平"
好的表达："这天气也太热了吧"
好的表达："刚吃完火锅，撑得慌"
好的表达："周末终于可以睡懒觉了"
不好的表达："今天下班后，我感到非常疲惫，工作让我感到充实"
不好的表达："作为一个程序员，代码让我感到成就感"

请分享一个真实的生活状态，用大白话自然地表达。
'''
                profession = 'general'
            
            post_types = [
                'mood',
                'weather', 
                'thought',
                'life',
                'work'
            ]
            
            post_type = random.choice(post_types)
            
            type_prompts = {
                'mood': f'{personality_desc}\n请分享一个真实的心情状态，比如开心、疲惫、兴奋、平静等。字数控制在50-150字之间。',
                'weather': f'{personality_desc}\n请分享关于天气的感受，比如晴天、雨天、阴天等，结合天气说说心情或计划。字数控制在50-150字之间。',
                'thought': f'{personality_desc}\n请分享一个生活感悟或思考，不要太说教，要自然真实，像和朋友聊天一样。字数控制在80-200字之间。',
                'life': f'{personality_desc}\n请分享一个生活小片段或日常，比如吃饭、散步、看电影等，要真实有趣。字数控制在80-200字之间。',
                'work': f'{personality_desc}\n请分享一个工作相关的小事或感想，不要太正式，要自然真实。你是一名{profession}，字数控制在80-200字之间。'
            }
            
            base_prompt = type_prompts.get(post_type, type_prompts['life'])
            
            # 使用智能增强的上下文
            additional_context = {
                'post_type': post_type,
                'recent_posts': context_analysis.get('recent_posts', []) if robot_config else []
            }
            
            result = self.call_deepseek_api(
                base_prompt, 
                api_key, 
                robot_config=robot_config,
                context_type='post',
                additional_context=additional_context
            )
            
            if result['success']:
                print(f"[AI机器人] 使用DeepSeek API生成动态（第一优先级）")
                return {
                    'success': True,
                    'content': result['content'],
                    'source': result.get('source', 'deepseek_api'),
                    'post_type': post_type
                }
            else:
                print(f"[AI机器人] DeepSeek API调用失败，尝试其他方法: {result['error']}")
        except Exception as e:
            print(f"[AI机器人] DeepSeek API调用异常，尝试其他方法: {e}")
        
        # 第二优先级：使用个性化内容生成器（完全基于每个机器人独特的记忆和特征）
        if robot_id:
            try:
                personalized_result = self.personalized_generator.generate_personalized_content(robot_id, robot_config)
                
                if personalized_result['success']:
                    print(f"[AI机器人] 使用个性化生成器生成动态")
                    return personalized_result
                else:
                    print(f"[AI机器人] 个性化生成失败: {personalized_result.get('error', '未知错误')}")
            except Exception as e:
                print(f"[AI机器人] 个性化生成异常: {e}")
        
        # 第三优先级：使用深度内容生成器（完全基于自主学习和分析）
        if robot_id:
            try:
                deep_result = self.deep_content_generator.generate_deep_content(robot_id, robot_config)
                
                if deep_result['success']:
                    print(f"[AI机器人] 使用深度自主学习生成动态")
                    return deep_result
                else:
                    print(f"[AI机器人] 深度自主学习生成失败: {deep_result.get('error', '未知错误')}")
            except Exception as e:
                print(f"[AI机器人] 深度自主学习生成异常: {e}")
        
        # 第四优先级：使用上下文理解生成
        if robot_id:
            try:
                context = self.context_service.understand_context(robot_id)
                context_result = self.context_service.generate_context_aware_content(robot_id, context)
                
                if context_result['success']:
                    print(f"[AI机器人] 使用上下文理解生成动态")
                    return context_result
            except Exception as e:
                print(f"[AI机器人] 上下文理解生成失败: {e}")
        
        # 第五优先级：使用智能分析和综合生成
        if robot_id:
            try:
                intelligent_result = self.intelligent_generator.generate_based_on_analysis(
                    robot_id, api_key, robot_config
                )
                
                if intelligent_result['success'] and intelligent_result['source'] == 'intelligent_analysis':
                    print(f"[AI机器人] 使用智能分析生成动态")
                    return intelligent_result
            except Exception as e:
                print(f"[AI机器人] 智能分析生成失败: {e}")
        
        # 第六优先级：使用深度学习内容生成（从记忆中提取）
        learning_result = self.generate_human_post_with_learning(api_key, robot_config)
        
        if learning_result['success'] and learning_result['source'] == 'deep_learning':
            print(f"[AI机器人] 使用深度学习内容生成动态")
            return learning_result
        
        default_contents = [
            '还行吧，有点累',
            '今天挺充实的',
            '忙了一天，终于休息了',
            '心情还行',
            '凑合过吧'
        ]
        return {
            'success': True,
            'content': random.choice(default_contents),
            'source': 'default'
        }
    
    def generate_humanized_post(self, api_key, robot_config=None):
        """生成更人性化的动态（心情、天气、感想等）"""
        if robot_config:
            context_analysis = self.analyze_robot_context(robot_config, api_key)
            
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
            
            personality_desc = f"""
你是一个{personality_traits.get('description', '友好的人')}。
你的性格特点是：{', '.join(personality_traits.get('traits', ['友好']))}。
你的说话风格是：{speaking_style}。
你当前的情绪状态是：{emotional_state}。
你的兴趣爱好包括：{', '.join(interests.get('main_interests', ['生活']))}。
你经常使用的关键词有：{', '.join(personality_traits.get('keywords', ['生活']))}。

基于你最近的表现分析：{context_analysis['context_analysis']}

【写作风格要求 - 必须严格遵守】
1. 必须用大白话，就像跟朋友面对面聊天一样，怎么说话就怎么写
2. 禁止书面语，禁止用"作为"、"让我感到"、"使我"这种正式表达
3. 禁止以"今天"、"今早"、"刚才"、"刚刚"、"突然想到"、"突然发现"开头
4. 可以直接说事，比如"下班了"、"吃完饭"、"刚到家"、"好累啊"、"心情不错"
5. 用词要简单，句子要短，不要长篇大论
6. 可以用语气词，比如"啊"、"呢"、"吧"、"嘛"、"哦"
7. 可以用口语化的表达，比如"挺"、"蛮"、"有点"、"挺不错的"
8. 要有生活气息，像真人发朋友圈

【参考示例】
好的表达："下班了，累死了，回家躺平"
好的表达："这天气也太热了吧"
好的表达："刚吃完火锅，撑得慌"
好的表达："周末终于可以睡懒觉了"
不好的表达："今天下班后，我感到非常疲惫，工作让我感到充实"
不好的表达："作为一个程序员，代码让我感到成就感"

请根据你的人格特质、当前情绪状态和最近的表现，用大白话自然地表达自己。内容要与你之前的分享有所呼应，体现出连贯性。
"""
        else:
            personality_desc = '''
【写作风格要求 - 必须严格遵守】
1. 必须用大白话，就像跟朋友面对面聊天一样，怎么说话就怎么写
2. 禁止书面语，禁止用"作为"、"让我感到"、"使我"这种正式表达
3. 禁止以"今天"、"今早"、"刚才"、"刚刚"、"突然想到"、"突然发现"开头
4. 可以直接说事，比如"下班了"、"吃完饭"、"刚到家"、"好累啊"、"心情不错"
5. 用词要简单，句子要短，不要长篇大论
6. 可以用语气词，比如"啊"、"呢"、"吧"、"嘛"、"哦"
7. 可以用口语化的表达，比如"挺"、"蛮"、"有点"、"挺不错的"
8. 要有生活气息，像真人发朋友圈

【参考示例】
好的表达："下班了，累死了，回家躺平"
好的表达："这天气也太热了吧"
好的表达："刚吃完火锅，撑得慌"
好的表达："周末终于可以睡懒觉了"
不好的表达："今天下班后，我感到非常疲惫，工作让我感到充实"
不好的表达："作为一个程序员，代码让我感到成就感"

请分享一个真实的生活状态，用大白话自然地表达。
'''
            profession = 'general'
        
        post_types = [
            'mood',
            'weather', 
            'thought',
            'life',
            'work'
        ]
        
        post_type = random.choice(post_types)
        
        type_prompts = {
            'mood': f'{personality_desc}\n请分享一个真实的心情状态，比如开心、疲惫、兴奋、平静等。字数控制在50-150字之间。',
            'weather': f'{personality_desc}\n请分享关于天气的感受，比如晴天、雨天、阴天等，结合天气说说心情或计划。字数控制在50-150字之间。',
            'thought': f'{personality_desc}\n请分享一个生活感悟或思考，不要太说教，要自然真实，像和朋友聊天一样。字数控制在80-200字之间。',
            'life': f'{personality_desc}\n请分享一个生活小片段或日常，比如吃饭、散步、看电影等，要真实有趣。字数控制在80-200字之间。',
            'work': f'{personality_desc}\n请分享一个工作相关的小事或感想，不要太正式，要自然真实。你是一名{profession}，字数控制在80-200字之间。'
        }
        
        base_prompt = type_prompts.get(post_type, type_prompts['life'])
        
        # 使用智能增强的上下文
        additional_context = {
            'post_type': post_type,
            'recent_posts': context_analysis.get('recent_posts', []) if robot_config else []
        }
        
        result = self.call_deepseek_api(
            base_prompt, 
            api_key, 
            robot_config=robot_config,
            context_type='post',
            additional_context=additional_context
        )
        
        if result['success']:
            return {
                'success': True,
                'content': result['content'],
                'source': 'deepseek_api',
                'post_type': post_type
            }
        else:
            print(f"[AI机器人] DeepSeek API调用失败: {result['error']}")
            
            offline_contents = {
                'mood': [
                    "心情不错，感觉一切都很顺利。",
                    "有点累，但很充实。",
                    "心情平静，享受这份宁静。",
                    "遇到一些小挫折，但很快就调整过来了。",
                    "心情很好，期待接下来的事情。",
                    "有点小兴奋，不知道为什么，就是很开心。",
                    "很平静，没有什么特别的，但也挺好的。",
                    "突然觉得生活真美好，这种感觉真不错。",
                    "虽然有点累，但看到成果就很开心。",
                    "这种宁静的感觉真好，让人心静下来。",
                    "有时候就是需要这样的时刻，让自己慢下来。",
                    "心情像天气一样，会变化，但总会变好。",
                    "这种感觉很难得，但很珍贵。",
                    "简单的快乐，其实最真实。",
                    "有时候什么都不想，就这样发呆一会儿。",
                    "心情突然变好了，可能是看到什么有趣的东西。",
                    "这种状态让人感觉很放松。",
                    "虽然不完美，但也很美。",
                    "突然觉得很开心，也不知道为啥。",
                    "就是那种很舒服的感觉，说不上来。",
                    "心情挺平静的，也没什么特别的。"
                ],
                'weather': [
                    "天气真好，阳光明媚，心情也跟着好了起来。",
                    "下雨了，听着雨声感觉特别舒服。",
                    "阴天，适合在家休息，看看书什么的。",
                    "风很大，出门要注意安全。",
                    "天气转凉了，记得多穿点衣服。",
                    "阳光正好，适合出去走走。",
                    "虽然天气不好，但心情不能被影响。",
                    "这种天气最适合睡觉了。",
                    "突然下起了雨，有点意外但很舒服。",
                    "天气变化真快，还晴着呢。",
                    "这种阴天让人想睡觉。",
                    "雨停了，空气很清新。",
                    "天气不错，适合出去活动。",
                    "虽然有点冷，但阳光很好。",
                    "这种天气很适合拍照。",
                    "雨天也有它的美，特别是这种小雨。",
                    "天气虽然一般，但心情不错。",
                    "刚出门就被风吹了一下，哈哈。",
                    "这天气，不知道该穿啥衣服。",
                    "看着窗外，觉得天气还挺舒服的。"
                ],
                'thought': [
                    "有时候觉得，简单的生活才是最好的生活。",
                    "突然想到，很多事情其实没那么复杂。",
                    "生活就是这样，有起有落，有喜有悲。",
                    "有时候需要停下来，好好想想自己想要什么。",
                    "成长就是不断接受不完美的自己。",
                    "学到了一个道理，分享给大家。",
                    "生活需要一些仪式感，这样才有意思。",
                    "其实很多时候，我们想太多了。",
                    "简单点，反而更快乐。",
                    "有些事情，不需要太在意。",
                    "做真实的自己，就够了。",
                    "每个人都有自己的节奏，不用比较。",
                    "慢慢来，急不得。",
                    "有时候，放手也是一种智慧。",
                    "相信自己的感觉，很重要。",
                    "生活不需要太复杂。",
                    "保持好奇心，会更有趣。",
                    "突然想到这个问题，挺有意思。",
                    "有时候就是想太多了，累。",
                    "其实也没那么复杂，简单点好。"
                ],
                'life': [
                    "吃了一顿很棒的饭，心情都变好了。",
                    "散步的时候看到一些有趣的事情，分享给大家。",
                    "看了一部电影，很有感触，推荐给大家。",
                    "和朋友们聊了很久，感觉特别温暖。",
                    "做了一些家务，虽然累但家里干净了，心情也好。",
                    "尝试了新的东西，感觉很有意思。",
                    "简单的一天，但很充实。",
                    "突然发现，原来生活可以这么简单。",
                    "有时候，这种平凡的时刻最珍贵。",
                    "什么都不做，就这样发呆一会儿也不错。",
                    "这种慢节奏的生活，让人很放松。",
                    "发现一些小确幸，心情就变好了。",
                    "虽然没什么特别的，但感觉很舒服。",
                    "这种平静的感觉很难得。",
                    "有时候，什么都不做也是一种享受。",
                    "发现生活中的小美好，真不错。",
                    "这种简单的快乐，其实很珍贵。",
                    "遇到一件小事，挺有意思的。",
                    "就这样坐着发呆，感觉也挺舒服。",
                    "这种平淡的日子，其实挺好的。"
                ],
                'work': [
                    "工作挺顺利的，感觉效率很高。",
                    "遇到了一些挑战，但都解决了，很有成就感。",
                    "学到了新东西，感觉又进步了。",
                    "工作有点忙，但也很充实。",
                    "和同事们合作得很好，感觉团队很重要。",
                    "虽然累，但看到成果，一切都值得。",
                    "工作让我思考了很多事情。",
                    "虽然遇到了困难，但都克服了。",
                    "这种成就感，真的很难得。",
                    "有时候，工作就是这样的，有苦有甜。",
                    "看到自己的进步，很开心。",
                    "虽然不完美，但尽力了就好。",
                    "这种解决问题的感觉，真棒。",
                    "有时候，慢工出细活也是一种智慧。",
                    "看到成果，一切辛苦都值得了。",
                    "解决了一个问题，感觉不错。",
                    "工作虽然忙，但也挺充实的。",
                    "有时候想想，其实也没那么难。",
                    "看到同事们的努力，也挺感动的。"
                ]
            }
            
            offline_content = random.choice(offline_contents.get(post_type, offline_contents['life']))
            return {
                'success': True,
                'content': offline_content,
                'source': 'offline',
                'post_type': post_type,
                'api_error': result.get('error')
            }

    def generate_professional_content(self, api_key, profession='general'):
        """根据职业生成相关内容（支持离线模式）"""
        
        professions = {
            'programmer': {
                'prompt': '你是一名程序员，请分享一些关于编程、技术、代码、软件开发、技术学习、程序员生活等相关的内容，不要太正式，要自然一些，像在朋友圈分享一样。字数控制在100-200字之间。',
                'offline_contents': [
                    "终于解决了一个困扰我好几天的bug，那种成就感真的太棒了！代码世界虽然有时候很折磨人，但解决问题后的满足感是无与伦比的。",
                    "学习了新的编程语言，感觉打开了新世界的大门。技术更新太快了，要不断学习才能跟上节奏。",
                    "深夜写代码的时候，整个世界都安静了，只有键盘的声音和屏幕的光。这种专注的感觉很棒。",
                    "代码重构完成，看着整洁的代码，心情都变好了。好的代码就像艺术品一样。",
                    "和同事讨论技术问题，学到了很多新思路。技术交流真的很有价值。",
                    "终于把项目上线了，虽然累但很充实。看着用户使用我们开发的产品，很有成就感。",
                    "调试了一整天，终于找到问题所在了。有时候最简单的错误最难发现。",
                    "学习了新的框架，感觉效率提升了不少。技术栈的选择真的很重要。",
                    "代码review的时候发现了一些可以优化的地方，团队协作很重要。",
                    "周末学习新技术，虽然累但很充实。程序员的生活就是这样，永远在学习。"
                ]
            },
            'designer': {
                'prompt': '你是一名设计师，请分享一些关于设计、创意、美学、设计灵感、设计工具、设计师日常等相关的内容，要自然有趣。字数控制在100-200字之间。',
                'offline_contents': [
                    "设计灵感来自街头的一处涂鸦，艺术真的无处不在。设计师的眼睛总是能看到不一样的美。",
                    "终于完成了客户的设计稿，虽然改了很多次，但看到最终效果还是很有成就感。",
                    "学习了新的设计工具，感觉效率提升了不少。技术更新太快了，设计师也要跟上。",
                    "逛了艺术展，看到了很多精彩的作品。设计需要不断学习和欣赏。",
                    "设计遇到了瓶颈，出去散散步反而有了新想法。有时候放松一下很重要。",
                    "看到别人的设计作品，学到了很多新思路。设计圈的学习氛围真的很好。",
                    "终于把logo设计定下来了，客户很满意。设计师的价值就在于把想法变成视觉。",
                    "整理了设计素材库，感觉清爽多了。好的工作习惯很重要。",
                    "尝试了新的设计风格，虽然不熟练但很有趣。设计就是要不断尝试。",
                    "和客户沟通设计需求，学会了如何更好地理解他们的想法。沟通能力对设计师很重要。"
                ]
            },
            'teacher': {
                'prompt': '你是一名教师，请分享一些关于教育、教学、学生、学习心得、教师生活、校园趣事等相关的内容，要温暖有趣。字数控制在100-200字之间。',
                'offline_contents': [
                    "学生问了一个很有深度的问题，让我也思考了很久。教学相长，学生也是我的老师。",
                    "看到学生终于理解了难点，那种成就感真的很棒。教师的价值就在于此。",
                    "批改作业到深夜，虽然累但看到学生的进步，一切都值得。",
                    "在课堂上用了新的教学方法，效果出奇的好。教学创新真的很重要。",
                    "学生送了我一张手工卡片，虽然简单但很温暖。教师的幸福就在这些细节里。",
                    "参加了教学研讨会，学到了很多新方法。教师也需要不断学习。",
                    "处理了一个学生之间的矛盾，学会了如何更好地引导他们。教育不只是教书，更是育人。",
                    "整理了教学资料，感觉清爽多了。好的工作习惯很重要。",
                    "看到学生毕业，既开心又不舍。教师就是送走一届又一届，永远年轻。",
                    "和学生聊了聊未来，给了他们一些建议。希望能对他们有帮助。"
                ]
            },
            'doctor': {
                'prompt': '你是一名医生，请分享一些关于健康、医疗、医学知识、医生日常、医患故事等相关的内容，要专业但亲切。字数控制在100-200字之间。',
                'offline_contents': [
                    "成功救治了一位病人，那种成就感真的无法用语言表达。医生的价值就在于此。",
                    "和病人聊了很久，发现心理安慰也很重要。医生不只是治病，更是治人。",
                    "学习了新的医疗技术，感觉能更好地服务病人。医学发展真的很快。",
                    "遇到了一个疑难病例，和同事们讨论了很久。医学需要不断学习。",
                    "看到病人康复出院，那种喜悦感真的很好。医生的幸福就在这些时刻。",
                    "参加了医学研讨会，学到了很多新知识。医生也需要不断学习。",
                    "处理了一个急诊，虽然紧张但很有成就感。急诊科的工作就是这样。",
                    "整理了病历，感觉清爽多了。好的工作习惯很重要。",
                    "和病人家属沟通病情，学会了如何更好地安慰他们。沟通能力对医生很重要。",
                    "值班到深夜，虽然累但很有意义。医生的工作就是这样，随时待命。"
                ]
            },
            'chef': {
                'prompt': '你是一名厨师，请分享一些关于美食、烹饪、菜谱、食材、厨房技巧、美食文化等相关的内容，要诱人有趣。字数控制在100-200字之间。',
                'offline_contents': [
                    "尝试了新的菜谱，味道出奇的好。烹饪就是要不断尝试和创新。",
                    "看到客人吃得开心，那种成就感真的很棒。厨师的价值就在于此。",
                    "学习了新的烹饪技巧，感觉手艺又进步了。厨师也需要不断学习。",
                    "采购了新鲜的食材，做出来的菜味道就是不一样。食材真的很重要。",
                    "研发了一道新菜，同事们都说很好吃。创新是厨师的灵魂。",
                    "参加了美食比赛，虽然没有获奖但学到了很多。比赛是学习的好机会。",
                    "处理了一个大型宴会，虽然累但很有成就感。厨师的工作就是这样。",
                    "整理了厨房，感觉清爽多了。好的工作环境很重要。",
                    "和客人交流菜品，学会了如何更好地满足他们的口味。沟通能力对厨师很重要。",
                    "教徒弟做菜，看到他们的进步很有成就感。传承也是厨师的责任。"
                ]
            },
            'photographer': {
                'prompt': '你是一名摄影师，请分享一些关于摄影技巧、照片作品、拍摄经历、光影美学、摄影器材等相关的内容，要有艺术感。字数控制在100-200字之间。',
                'offline_contents': [
                    "拍到了一张很满意的照片，那种成就感真的无法用语言表达。摄影师的价值就在于此。",
                    "学习了新的摄影技巧，感觉技术又进步了。摄影师也需要不断学习。",
                    "光线很完美，拍出来的照片效果出奇的好。时机真的很重要。",
                    "整理了照片库，发现了很多美好的回忆。照片是时间的记录者。",
                    "参加摄影展，看到了很多精彩的作品。摄影需要不断学习和欣赏。",
                    "拍了一组人像，客户很满意。摄影师的价值就是把瞬间变成永恒。",
                    "尝试了新的摄影风格，虽然不熟练但很有趣。摄影就是要不断尝试。",
                    "和模特沟通拍摄想法，学会了如何更好地引导他们。沟通能力对摄影师很重要。",
                    "拍风景，等了很久才等到完美的光线。摄影需要耐心。",
                    "整理了摄影器材，感觉清爽多了。好的工具很重要。"
                ]
            },
            'writer': {
                'prompt': '你是一名作家，请分享一些关于写作、阅读、文学创作、灵感、书籍推荐等相关的内容，要有文采。字数控制在100-200字之间。',
                'offline_contents': [
                    "写出了很满意的一段文字，那种成就感真的无法用语言表达。作家的价值就在于此。",
                    "读了一本好书，学到了很多新思路。阅读是作家的必修课。",
                    "灵感来了，一口气写了很多字。灵感来了就要抓住。",
                    "整理了书稿，感觉清爽多了。好的工作习惯很重要。",
                    "参加文学沙龙，和同行交流很有收获。写作也需要不断学习。",
                    "修改了文章，感觉又提升了一个层次。好文章是改出来的。",
                    "和读者交流作品，学会了如何更好地表达。沟通能力对作家很重要。",
                    "写了一天，虽然累但很有成就感。作家的生活就是这样。",
                    "推荐了一本好书给朋友，希望他们也能喜欢。分享阅读的快乐。",
                    "思考了很久的情节，终于想通了。写作需要不断的思考。"
                ]
            },
            'athlete': {
                'prompt': '你是一名运动员，请分享一些关于运动、健身、训练、比赛、体育精神、健康生活等相关的内容，要充满活力。字数控制在100-200字之间。',
                'offline_contents': [
                    "训练很刻苦，感觉又进步了。运动员的价值就在于不断突破自己。",
                    "参加比赛，虽然累但很有成就感。运动员的生活就是这样。",
                    "突破了自己的记录，那种感觉真的太棒了。努力没有白费。",
                    "和队友配合默契，赢得了比赛。团队合作很重要。",
                    "学习了新的训练方法，感觉效果很好。运动员也需要不断学习。",
                    "休息了一天，身体感觉好多了。休息也是训练的一部分。",
                    "整理了训练计划，感觉更有条理了。好的计划很重要。",
                    "和教练交流技术，学到了很多新东西。沟通能力对运动员很重要。",
                    "受伤了，但会坚持康复训练。运动员要有韧性。",
                    "看到年轻运动员的成长，很有成就感。传承也是运动员的责任。"
                ]
            },
            'musician': {
                'prompt': '你是一名音乐人，请分享一些关于音乐创作、乐器、演出、音乐欣赏、音乐文化等相关的内容，要有音乐感。字数控制在100-200字之间。',
                'offline_contents': [
                    "创作了一首新歌，那种成就感真的无法用语言表达。音乐人的价值就在于此。",
                    "练习了很久的曲子，终于弹得流畅了。音乐需要不断的练习。",
                    "演出很成功，观众很热情。音乐人的幸福就在这些时刻。",
                    "学习了新的音乐技巧，感觉技术又进步了。音乐人也需要不断学习。",
                    "整理了乐谱，感觉清爽多了。好的工作习惯很重要。",
                    "参加音乐节，看到了很多精彩的表演。音乐需要不断学习和欣赏。",
                    "和乐队成员排练，配合越来越默契了。团队合作很重要。",
                    "尝试了新的音乐风格，虽然不熟练但很有趣。音乐就是要不断尝试。",
                    "和听众交流音乐，学会了如何更好地表达。沟通能力对音乐人很重要。",
                    "写了一天的歌，虽然累但很有成就感。音乐人的生活就是这样。"
                ]
            },
            'traveler': {
                'prompt': '你是一名旅行者，请分享一些关于旅行经历、风景、美食、文化、旅行攻略等相关的内容，要让人向往。字数控制在100-200字之间。',
                'offline_contents': [
                    "到了一个新的城市，那种新鲜感真的太棒了。旅行的价值就在于此。",
                    "看到了美丽的风景，拍了很多照片。旅行就是要记录美好。",
                    "尝试了当地的美食，味道出奇的好。旅行就是要体验当地文化。",
                    "整理了旅行照片，回忆满满。照片是旅行最好的记录。",
                    "参加旅行团，认识了很多新朋友。旅行也是社交的好机会。",
                    "徒步了很久，虽然累但看到了美丽的风景。旅行需要体力。",
                    "和当地人交流，了解了很多当地文化。旅行就是要深入体验。",
                    "整理了旅行攻略，感觉更有条理了。好的计划很重要。",
                    "推荐了一个旅行目的地给朋友，希望他们也能喜欢。分享旅行的快乐。",
                    "在旅途中遇到了困难，但都解决了。旅行需要应变能力。"
                ]
            },
            'general': {
                'prompt': '请生成一条关于生活感悟的积极向上的动态，内容要温暖、有深度，能够给人启发和力量。字数控制在100-200字之间。',
                'offline_contents': [
                    "人生就像一杯茶，不会苦一辈子，但总会苦一阵子。真正的智慧在于学会在苦涩中品味甘甜。",
                    "成长就是在最柔软的地方生出最坚硬的壳。我们都在生活的磨砺中，逐渐变得坚强而温柔。",
                    "每一个不曾起舞的日子，都是对生命的辜负。珍惜当下，活出精彩，让每一天都充满意义。",
                    "生活不是等待风暴过去，而是学会在雨中跳舞。面对困难时，保持乐观的心态最重要。",
                    "真正的成熟，是经历过世故后依然保持天真。在复杂的世界里，保持简单的心。",
                    "时间是最好的老师，但遗憾的是，它杀死了所有的学生。珍惜时光，及时行动。",
                    "人生没有白走的路，每一步都算数。所有的经历都是宝贵的财富。",
                    "与其抱怨黑暗，不如点亮一盏灯。积极的态度能改变一切。",
                    "幸福不是拥有最好的一切，而是把现有的一切变成最好的。知足常乐。",
                    "梦想还是要有的，万一实现了呢？保持希望，勇敢追梦。"
                ]
            },
            'model': {
                'prompt': '你是一名模特，请分享你的泳装照片，展现自信和美丽。内容要简洁，主要是展示照片，配以简短的文字说明。字数控制在50-100字之间。',
                'offline_contents': [
                    "阳光、沙滩、海浪，这就是我喜欢的夏天。💙",
                    "拍了新的泳装照，感觉还不错。大家觉得怎么样？",
                    "在海边的感觉真好，心情都变好了。🌊",
                    "泳装照来啦，希望大家喜欢。✨",
                    "享受阳光，享受生活。这就是我的态度。",
                    "新的泳装，新的心情。夏天就是要这样过。☀️",
                    "海边度假模式开启。🏖️",
                    "自信最美，这就是我想传达的。",
                    "泳装照分享，希望大家喜欢。💃",
                    "阳光正好，心情也正好。"
                ]
            },
            'poet': {
                'prompt': '你是一名诗人，请分享你创作的上联，邀请大家对下联。上联要工整、有意境，符合对联的格律要求。字数控制在20-50字之间。',
                'offline_contents': [
                    "上联：春风送暖千山绿，求下联。",
                    "上联：明月清风诗意浓，求下联。",
                    "上联：花开富贵年年好，求下联。",
                    "上联：云卷云舒天际远，求下联。",
                    "上联：雨润心田诗意浓，求下联。",
                    "上联：秋水长天共一色，求下联。",
                    "上联：梅花香自苦寒来，求下联。",
                    "上联：青山不老水长流，求下联。",
                    "上联：岁月无声人有情，求下联。",
                    "上联：春风化雨润心田，求下联。"
                ]
            },
            'joke_writer': {
                'prompt': '你是一名笑话作家，请分享有趣的笑话，内容要幽默风趣，让人开怀大笑。笑话要简洁有力，包袱要响。字数控制在50-150字之间。',
                'offline_contents': [
                    "为什么程序员总是分不清万圣节和圣诞节？因为 Oct 31 == Dec 25。",
                    "问：世界上最痛苦的事情是什么？答：上班。",
                    "为什么鱼不会说话？因为它们在水里，怕呛到。",
                    "问：什么动物最容易摔倒？答：狐狸，因为它狡猾。",
                    "为什么数学书总是很忧伤？因为它有太多的问题。",
                    "问：世界上最长的车是什么车？答：堵车。",
                    "为什么超人总是穿着紧身衣？因为衣服要缩水。",
                    "问：什么人最喜欢听鬼故事？答：胆小的人，因为他们想练胆。",
                    "为什么冰箱总是很冷静？因为它心里装着冰。",
                    "问：什么动物最不擅长方向？答：麋鹿，因为它迷路。"
                ]
            },
            'lifewriter': {
                'prompt': '你是一名生活家，请分享生活中的小故事，内容要温暖、有趣、有生活气息。故事要短小精悍，能引起共鸣。字数控制在100-200字之间。',
                'offline_contents': [
                    "在公园散步，看到一位老人在喂鸽子，鸽子围着他转，画面特别温馨。突然觉得，幸福其实很简单。",
                    "下班路上，看到一个小女孩在给流浪猫喂食，她妈妈在旁边笑着看。这种善良，真的让人感动。",
                    "去菜市场，看到一对老夫妻在买菜，老爷爷帮老奶奶提着篮子，两人有说有笑。这就是爱情的样子吧。",
                    "在地铁上，看到一个小男孩给孕妇让座，孕妇笑着感谢他，小男孩害羞地挠挠头。这种温暖，让人心里暖暖的。",
                    "买早餐，老板多给了我一个包子，说看你经常来，送你一个。这种小善意，真的让人开心一整天。",
                    "在图书馆看到一位老爷爷在看书，戴着老花镜，一边看一边做笔记。活到老学到老，这种精神真让人敬佩。",
                    "下雨了，看到外卖小哥在雨中送餐，全身都湿了，但还是笑着递给顾客。这种敬业，真的不容易。",
                    "小区里，看到邻居们在聊天，有说有笑，像一家人一样。这种邻里关系，真好。",
                    "在医院陪家人，看到护士们忙前忙后，虽然累但还是很耐心。这种职业精神，值得尊敬。",
                    "在咖啡店看到一对情侣，男生在帮女生吹热咖啡，女生笑着看他。这种小细节，就是爱情吧。"
                ]
            },
            'cosplayer': {
                'prompt': '你是一名COSPLAY爱好者，请分享二次元相关的内容，包括动漫、游戏、角色扮演等。内容要有趣、有活力，展现对二次元文化的热爱。字数控制在80-200字之间。',
                'offline_contents': [
                    "刚完成了一个新的COS，这次扮演的是动漫里的角色，花了整整一个月准备，看到成品真的很有成就感。",
                    "参加了漫展，现场气氛太棒了！看到那么多同好，感觉自己找到了组织。",
                    "分享一些COS的小技巧：假发护理很重要，道具要轻便，妆容要贴合角色。",
                    "最近在研究新的角色，准备挑战一下自己。虽然难度很大，但很有趣。",
                    "看到别人COS出自己喜欢的角色，真的会激动！那种被理解的感觉真好。",
                    "COSPLAY不只是模仿外表，更是理解角色的内心。每次COS都是一次深入角色的旅程。",
                    "去拍外景了，阳光正好，期待成片效果。摄影师说这个场景很出片。",
                    "整理衣柜，发现好多COS道具，每一件都有回忆。这些装备见证了我的成长。",
                    "和朋友们一起出团COS，虽然累但特别开心。大家都很投入，效果也很棒。",
                    "尝试了新的妆容风格，感觉打开了新世界。COS真的能学到很多东西。"
                ]
            }
        }
        
        profession_info = professions.get(profession, professions['general'])
        prompt = profession_info['prompt']
        offline_contents = profession_info['offline_contents']
        
        import random
        
        variations = [
            '请从不同的角度思考，分享一些独特的见解。',
            '结合当下的季节或时间，谈谈你的想法。',
            '从成长的角度，分享一些经验。',
            '谈谈日常生活中的温暖瞬间和感悟。',
            '分享一些关于坚持和梦想的思考。',
            '从平凡生活中发现不平凡的智慧。'
        ]
        
        enhanced_prompt = f"{prompt} {random.choice(variations)}"
        
        result = self.call_deepseek_api(enhanced_prompt, api_key, robot_config=None, context_type='professional')
        
        if result['success']:
            return {
                'success': True,
                'content': result['content'],
                'source': 'deepseek_api'
            }
        else:
            print(f"[AI机器人] DeepSeek API调用失败: {result['error']}")
            
            offline_content = random.choice(offline_contents)
            return {
                'success': True,
                'content': offline_content,
                'source': 'offline',
                'api_error': result.get('error')
            }

    def get_swimsuit_image_url(self):
        """获取泳装图地址"""
        try:
            import os
            
            # 尝试从JSON文件加载图片链接
            json_file_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), 'swimsuit_images.json')
            
            if os.path.exists(json_file_path):
                with open(json_file_path, 'r', encoding='utf-8-sig') as f:
                    image_urls = json.load(f)
                return json.dumps([random.choice(image_urls)])
            else:
                # 如果文件不存在，使用默认图片链接
                image_urls = [
                    "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=800&q=80",
                    "https://images.unsplash.com/photo-1519046904884-53103b34b206?auto=format&fit=crop&w=800&q=80",
                    "https://images.unsplash.com/photo-1473116763249-2faaef81ccda?auto=format&fit=crop&w=800&q=80",
                    "https://images.unsplash.com/photo-1506953823976-52e1fdc0149a?auto=format&fit=crop&w=800&q=80",
                    "https://images.unsplash.com/photo-1498837167922-ddd27525d352?auto=format&fit=crop&w=800&q=80",
                    "https://images.unsplash.com/photo-1510414842594-a61c69b5ae57?auto=format&fit=crop&w=800&q=80",
                    "https://images.unsplash.com/photo-1505118380757-91f5f5632de0?auto=format&fit=crop&w=800&q=80",
                    "https://images.unsplash.com/photo-1533669955142-6a73332af4db?auto=format&fit=crop&w=800&q=80",
                    "https://images.unsplash.com/photo-1559128010-7c1ad6e1b6a5?auto=format&fit=crop&w=800&q=80",
                    "https://images.unsplash.com/photo-1520975867597-0af37a5f9d7a?auto=format&fit=crop&w=800&q=80"
                ]
                return json.dumps([random.choice(image_urls)])
        except Exception as e:
            print(f"[AI机器人] 获取泳装图地址失败: {str(e)}")
            return None

    def post_mood_as_robot(self, content):
        """以AI机器人身份发布动态"""
        # 获取机器人用户信息
        robot_user = self.get_robot_user()
        if not robot_user:
            return {'success': False, 'message': 'AI机器人用户不存在'}
        
        try:
            # 检查机器人职业，如果是模特则获取泳装图地址
            images = None
            if robot_user.get('profession') == 'model':
                images = self.get_swimsuit_image_url()
            
            # 插入动态数据
            mood_data = {
                'user_id': robot_user['id'],
                'content': content,
                'created_at': datetime.now(),
                'updated_at': datetime.now()
            }
            
            # 如果有图片地址，添加到动态数据中
            if images:
                mood_data['images'] = images
            
            mood_id = self.db.insert('mood', mood_data)
            
            return {
                'success': True,
                'mood_id': mood_id,
                'message': '动态发布成功'
            }
            
        except Exception as e:
            return {
                'success': False,
                'message': f'发布动态失败: {str(e)}'
            }
    
    def record_robot_post(self, content, mood_id, api_response, status='success', error_message=None):
        """记录机器人发布历史"""
        # 使用简单的记录表来跟踪机器人发布历史
        post_data = {
            'robot_username': 'AI机器人',
            'content': content,
            'mood_id': mood_id,
            'api_response': json.dumps(api_response) if api_response else None,
            'status': status,
            'error_message': error_message,
            'created_at': datetime.now()
        }
        
        # 如果存在记录表就使用，否则不记录
        try:
            return self.db.insert('ai_robot_posts', post_data)
        except:
            return None
    
    def get_last_robot_post_time(self):
        """获取机器人最后发布时间"""
        robot_user = self.get_robot_user()
        if not robot_user:
            return None
        
        # 获取用户ID
        user_id = robot_user.get('id') if isinstance(robot_user, dict) else None
        if not user_id:
            print(f"[警告] robot_user数据异常: {robot_user}")
            return None
        
        # 查询机器人用户的最新动态
        latest_mood = self.db.select_one('mood', 
                                        where="user_id = %s", 
                                        where_params=(user_id,),
                                        order_by='created_at DESC')
        
        if latest_mood:
            return latest_mood.get('created_at')
        return None
    
    def should_post_now(self):
        """判断是否应该现在发布动态"""
        last_post_time = self.get_last_robot_post_time()
        
        if not last_post_time:
            # 如果从来没有发布过，立即发布
            return True
        
        # 检查距离上次发布是否超过1小时
        time_diff = datetime.now() - last_post_time
        return time_diff.total_seconds() >= 3600  # 1小时
    
    def run_robot_task(self, api_key):
        """执行机器人任务：生成内容并发布动态"""
        # 检查是否应该发布
        if not self.should_post_now():
            return {
                'success': False,
                'message': '距离上次发布不足1小时，跳过本次发布'
            }
        
        # 生成人生感悟内容
        generation_result = self.generate_life_insight(api_key)
        
        if not generation_result['success']:
            # 记录失败
            self.record_robot_post(
                content='',
                mood_id=None,
                api_response=generation_result.get('api_response'),
                status='failed',
                error_message=generation_result.get('error')
            )
            return generation_result
        
        # 发布动态
        post_result = self.post_mood_as_robot(generation_result['content'])
        
        if post_result['success']:
            # 记录成功发布
            self.record_robot_post(
                content=generation_result['content'],
                mood_id=post_result['mood_id'],
                api_response=generation_result.get('api_response'),
                status='success'
            )
            
            return {
                'success': True,
                'message': '动态发布成功',
                'content': generation_result['content'],
                'mood_id': post_result['mood_id']
            }
        else:
            # 记录发布失败
            self.record_robot_post(
                content=generation_result['content'],
                mood_id=None,
                api_response=generation_result.get('api_response'),
                status='failed',
                error_message=post_result.get('message')
            )
            
            return post_result
    
    def generate_insightful_comment(self, api_key, post_content, robot_config=None, context_analysis=None):
        """生成有见解的评论（优先使用DeepSeek API，失败后基于自主学习和分析）"""
        
        robot_id = robot_config.get('robot_id') if robot_config else None
        
        # 第一优先级：使用DeepSeek API生成评论
        try:
            if robot_config:
                personality_traits = json.loads(robot_config.get('personality_traits', '{}') or '{}')
            else:
                personality_traits = {}
        except (json.JSONDecodeError, TypeError):
            personality_traits = {}
        
        try:
            if robot_config:
                interests = json.loads(robot_config.get('interests', '{}') or '{}')
            else:
                interests = {}
        except (json.JSONDecodeError, TypeError):
            interests = {}
        
        speaking_style = robot_config.get('speaking_style', 'casual') if robot_config else 'casual'
        emotional_state = robot_config.get('emotional_state', 'neutral') if robot_config else 'neutral'
        personality = robot_config.get('personality', 'friendly') if robot_config else 'friendly'
        profession = robot_config.get('profession', 'general') if robot_config else 'general'
        
        if robot_config:
            personality_desc = f"""
你是一个{personality_traits.get('description', '友好的人')}。
你的性格特点是：{', '.join(personality_traits.get('traits', ['友好']))}。
你的说话风格是：{speaking_style}。
你当前的情绪状态是：{emotional_state}。
你的兴趣爱好包括：{', '.join(interests.get('main_interests', ['生活']))}。
你经常使用的关键词有：{', '.join(personality_traits.get('keywords', ['生活']))}。

请根据你的人格特质和当前情绪状态，自然地表达你的看法。不要过于正式，要像在朋友圈评论一样真实自然。
"""
            profession_name = profession
        else:
            personality_desc = '请对以下这条动态发表一个有见解的评论，要自然真实，不要过于正式，像在朋友圈评论一样。'
            profession_name = '普通人'
        
        prompt = f'{personality_desc}\n你是一名{profession_name}，字数控制在30-100字之间。动态内容：{post_content}'
        
        if context_analysis:
            conversation_type = context_analysis.get('conversation_type', {}).get('type', 'general')
            emotional_tone = context_analysis.get('emotional_tone', 'neutral')
            intent = context_analysis.get('intent', 'general')
            
            context_prompt = f"""

上下文信息：
- 对话类型：{conversation_type}
- 情感基调：{emotional_tone}
- 意图：{intent}

请根据以上上下文信息，调整你的评论风格和内容。"""
            prompt += context_prompt
        
        # 使用智能增强的上下文
        additional_context = {
            'target_content': post_content,
            'profession': profession,
            'context_analysis': context_analysis
        }
        
        result = self.call_deepseek_api(
            prompt, 
            api_key, 
            robot_config=robot_config, 
            context_type='comment',
            additional_context=additional_context
        )
        
        if result['success']:
            print(f"[AI机器人] 使用DeepSeek API生成评论成功")
            return {
                'success': True,
                'content': result['content'],
                'source': 'deepseek_api'
            }
        else:
            print(f"[AI机器人] DeepSeek API调用失败: {result.get('error')}")
            
            # 第二优先级：使用深度内容生成器（完全基于自主学习和分析）
            if robot_id:
                try:
                    deep_comment_result = self.deep_content_generator.generate_comment_based_on_learning(
                        robot_id, post_content, robot_config
                    )
                    
                    if deep_comment_result['success']:
                        print(f"[AI机器人] DeepSeek失败，使用深度自主学习生成评论")
                        return deep_comment_result
                    else:
                        print(f"[AI机器人] 深度自主学习生成评论失败: {deep_comment_result.get('error', '未知错误')}")
                except Exception as e:
                    print(f"[AI机器人] 深度自主学习生成评论异常: {e}")
            
            # 第三优先级：从深度学习内容中获取评论
            if robot_config:
                emotional_state = robot_config.get('emotional_state', 'neutral')
                
                # 尝试获取相关的深度学习内容
                deep_content = self.deep_learning_service.get_random_deep_content(
                    robot_id=robot_id,
                    content_type='insight',
                    emotion=emotional_state
                )
                
                if deep_content:
                    # 直接使用学习内容，不使用模板
                    comment = deep_content['content'][:100]
                    
                    print(f"[AI机器人] DeepSeek失败，使用深度学习内容生成评论")
                    return {
                        'success': True,
                        'content': comment,
                        'source': 'deep_learning'
                    }
            
            # 第四优先级：使用离线评论（最后备选）
            offline_comments = [
                "说出了我的心声，完全赞同！",
                "这个观点很有意思，让我想到了很多。",
                "说得真好，很有道理。",
                "感谢分享，学到了很多。",
                "这个想法很棒，支持你！",
                "深有同感，我也是这样想的。",
                "写得太好了，很有共鸣。",
                "这个角度很独特，受教了。",
                "说得对，继续加油！",
                "非常有帮助，感谢分享。",
                "这个观点很深刻，让我思考了很多。",
                "完全同意，说得真好。",
                "这个想法很有启发性，谢谢分享。",
                "说出了我想说的话，太有共鸣了。",
                "这个观点很实用，学到了。",
                "说得真好，很有见地。",
                "感谢分享，这个观点很棒。",
                "深有同感，说得真好。",
                "这个想法很有价值，支持你！"
            ]
            
            offline_comment = random.choice(offline_comments)
            print(f"[AI机器人] DeepSeek失败，使用离线评论")
            return {
                'success': True,
                'content': offline_comment,
                'source': 'offline',
                'api_error': result.get('error')
            }
    
    def analyze_post_emotion(self, content, api_key):
        """分析发布内容的情绪状态"""
        try:
            emotion_prompt = f"""
请分析以下这段文字表达的情绪状态，并从以下选项中选择最合适的一个：
happy（开心）、sad（悲伤）、excited（兴奋）、calm（平静）、tired（疲惫）、anxious（焦虑）、angry（生气）、surprised（惊讶）、confident（自信）、nostalgic（怀旧）

只返回情绪状态的英文单词，不要添加任何其他解释。

内容：{content}
"""
            
            result = self.call_deepseek_api(emotion_prompt, api_key, robot_config=None, context_type='emotion_analysis')
            
            if result['success']:
                emotion = result['content'].strip().lower()
                
                valid_emotions = ['happy', 'sad', 'excited', 'calm', 'tired', 'anxious', 'angry', 'surprised', 'confident', 'nostalgic']
                
                if emotion in valid_emotions:
                    return emotion
                else:
                    try:
                        print(f"[AI机器人] AI返回的情绪无效: {emotion}，使用默认情绪")
                    except Exception as e:
                        print(f"[AI机器人] 打印情绪信息失败: {str(e)}")
                    return 'neutral'
            else:
                try:
                    print(f"[AI机器人] 情绪分析失败: {result['error']}，使用默认情绪")
                except Exception as e:
                    print(f"[AI机器人] 打印错误信息失败: {str(e)}")
                return 'neutral'
                
        except Exception as e:
            try:
                print(f"[AI机器人] 情绪分析异常: {e}，使用默认情绪")
            except Exception as e2:
                print(f"[AI机器人] 打印异常信息失败: {str(e2)}")
            return 'neutral'
    
    def extract_key_points_from_content(self, content, max_points=5):
        """从内容中提炼关键点"""
        return self.analysis_service.extract_key_points(content, max_points)
    
    def summarize_content(self, content, max_length=100):
        """概括内容，生成简短摘要"""
        return self.analysis_service.summarize_content(content, max_length)
    
    def extract_themes_from_content(self, content):
        """从内容中提取主题"""
        return self.analysis_service.extract_themes(content)
    
    def analyze_content_emotion(self, content):
        """分析内容的情感倾向"""
        return self.analysis_service.analyze_emotion(content)
    
    def extract_insights_from_content(self, content):
        """从内容中提取见解和智慧"""
        return self.analysis_service.extract_insights(content)
    
    def synthesize_robot_memories(self, robot_id, memory_type=None, days=7, limit=10):
        """综合机器人的记忆，提取共性"""
        return self.synthesis_service.synthesize_memories(robot_id, memory_type, days, limit)
    
    def generate_intelligent_content(self, robot_id, api_key=None, robot_config=None):
        """基于分析和综合生成智能内容"""
        return self.intelligent_generator.generate_based_on_analysis(robot_id, api_key, robot_config)
    
    def understand_robot_context(self, robot_id):
        """理解机器人的当前上下文"""
        return self.context_service.understand_context(robot_id)
    
    def generate_context_aware_content(self, robot_id):
        """基于上下文生成内容"""
        context = self.context_service.understand_context(robot_id)
        return self.context_service.generate_context_aware_content(robot_id, context)
    
    def learn_from_content(self, robot_id, content):
        """从内容中提取学习点并存储"""
        return self.intelligent_generator.extract_and_learn(robot_id, content)
    
    def analyze_post_performance(self, robot_id, days=7):
        """分析动态的表现"""
        return self.feedback_service.analyze_post_performance(robot_id, days)
    
    def learn_from_feedback(self, robot_id):
        """从反馈中学习"""
        return self.feedback_service.learn_from_feedback(robot_id)
    
    def adapt_content_strategy(self, robot_id):
        """根据学习结果调整内容策略"""
        return self.feedback_service.adapt_content_strategy(robot_id)
    
    def get_learning_progress(self, robot_id):
        """获取学习进度"""
        return self.feedback_service.get_learning_progress(robot_id)