"""
AI机器人服务模块
处理DeepSeek API调用和机器人逻辑
"""

import json
import requests
import time
from datetime import datetime, timedelta
try:
    from config.database import BaseMySql
except ImportError:
    # 当直接运行模块时，使用绝对导入
    import sys
    import os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
    from config.database import BaseMySql


class AIRobotService:
    """AI机器人服务类"""
    
    def __init__(self):
        self.db = BaseMySql()
    
    def get_robot_user(self):
        """获取AI机器人用户信息"""
        return self.db.select_one('users', where="username = %s", where_params=('AI机器人',))
    
    def call_deepseek_api(self, prompt, api_key, api_url=None, max_retries=3):
        """调用DeepSeek API生成内容（带重试机制）"""
        if not api_url:
            api_url = 'https://api.deepseek.com/v1/chat/completions'
        
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {api_key}'
        }
        
        data = {
            'model': 'deepseek-chat',
            'messages': [
                {
                    'role': 'system',
                    'content': '你是一个擅长写人生感悟的AI助手，请用温暖、积极、有深度的语言表达。'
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
                    
                    return {
                        'success': True,
                        'content': content,
                        'api_response': result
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
                    print(f"[DeepSeek API] 响应内容: {response.text[:200]}")
                    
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
    
    def generate_life_insight_offline(self):
        """离线模式：使用预定义的人生感悟"""
        insights = [
            "人生就像一杯茶，不会苦一辈子，但总会苦一阵子。真正的智慧在于学会在苦涩中品味甘甜。",
            "成长就是在最柔软的地方生出最坚硬的壳。我们都在生活的磨砺中，逐渐变得坚强而温柔。",
            "每一个不曾起舞的日子，都是对生命的辜负。珍惜当下，活出精彩，让每一天都充满意义。",
            "生活不是等待风暴过去，而是学会在雨中跳舞。面对困难时，保持乐观的心态最重要。",
            "真正的成熟，是经历过世故后依然保持天真。在复杂的世界里，保持简单的心。",
            "时间是最好的老师，但遗憾的是，它杀死了所有的学生。珍惜时光，及时行动。",
            "人生没有白走的路，每一步都算数。所有的经历都是宝贵的财富。",
            "与其抱怨黑暗，不如点亮一盏灯。积极的态度能改变一切。",
            "幸福不是拥有最好的一切，而是把现有的一切变成最好的。知足常乐。",
            "梦想还是要有的，万一实现了呢？保持希望，勇敢追梦。",
            "真正的强大，不是征服别人，而是能够控制自己。自律是成功的关键。",
            "生活就像一面镜子，你笑它也笑，你哭它也哭。保持微笑，生活会更美好。",
            "人生最大的遗憾不是失败，而是我本可以。勇敢尝试，不留遗憾。",
            "简单的生活，就是最美的生活。回归本真，享受平凡中的幸福。",
            "真正的友谊，不在于朝夕相处，而在于心灵相通。珍惜身边的每一个朋友。"
        ]
        
        import random
        content = random.choice(insights)
        
        return {
            'success': True,
            'content': content,
            'source': 'offline_mode'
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
        result = self.call_deepseek_api(enhanced_prompt, api_key)
        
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
    
    def post_mood_as_robot(self, content):
        """以AI机器人身份发布动态"""
        # 获取机器人用户信息
        robot_user = self.get_robot_user()
        if not robot_user:
            return {'success': False, 'message': 'AI机器人用户不存在'}
        
        try:
            # 插入动态数据
            mood_data = {
                'user_id': robot_user['id'],
                'content': content,
                'created_at': datetime.now(),
                'updated_at': datetime.now()
            }
            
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