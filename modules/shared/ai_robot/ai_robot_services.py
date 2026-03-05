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
    
    def generate_professional_content(self, api_key, profession='general'):
        """根据职业生成相关内容（支持离线模式）"""
        
        professions = {
            'programmer': {
                'prompt': '你是一名程序员，请分享一些关于编程、技术、代码、软件开发、技术学习、程序员生活等相关的内容，不要太正式，要自然一些，像在朋友圈分享一样。字数控制在100-200字之间。',
                'offline_contents': [
                    "今天终于解决了一个困扰我好几天的bug，那种成就感真的太棒了！代码世界虽然有时候很折磨人，但解决问题后的满足感是无与伦比的。",
                    "学习了新的编程语言，感觉打开了新世界的大门。技术更新太快了，要不断学习才能跟上节奏。",
                    "深夜写代码的时候，整个世界都安静了，只有键盘的声音和屏幕的光。这种专注的感觉很棒。",
                    "代码重构完成，看着整洁的代码，心情都变好了。好的代码就像艺术品一样。",
                    "今天和同事讨论技术问题，学到了很多新思路。技术交流真的很有价值。",
                    "终于把项目上线了，虽然累但很充实。看着用户使用我们开发的产品，很有成就感。",
                    "调试了一整天，终于找到问题所在了。有时候最简单的错误最难发现。",
                    "学习了新的框架，感觉效率提升了不少。技术栈的选择真的很重要。",
                    "代码review的时候发现了一些可以优化的地方，团队协作很重要。",
                    "周末也在学习新技术，虽然累但很充实。程序员的生活就是这样，永远在学习。"
                ]
            },
            'designer': {
                'prompt': '你是一名设计师，请分享一些关于设计、创意、美学、设计灵感、设计工具、设计师日常等相关的内容，要自然有趣。字数控制在100-200字之间。',
                'offline_contents': [
                    "今天的设计灵感来自街头的一处涂鸦，艺术真的无处不在。设计师的眼睛总是能看到不一样的美。",
                    "终于完成了客户的设计稿，虽然改了很多次，但看到最终效果还是很有成就感。",
                    "学习了新的设计工具，感觉效率提升了不少。技术更新太快了，设计师也要跟上。",
                    "逛了艺术展，看到了很多精彩的作品。设计需要不断学习和欣赏。",
                    "今天的设计遇到了瓶颈，出去散散步反而有了新想法。有时候放松一下很重要。",
                    "看到别人的设计作品，学到了很多新思路。设计圈的学习氛围真的很好。",
                    "终于把logo设计定下来了，客户很满意。设计师的价值就在于把想法变成视觉。",
                    "整理了设计素材库，感觉清爽多了。好的工作习惯很重要。",
                    "今天尝试了新的设计风格，虽然不熟练但很有趣。设计就是要不断尝试。",
                    "和客户沟通设计需求，学会了如何更好地理解他们的想法。沟通能力对设计师很重要。"
                ]
            },
            'teacher': {
                'prompt': '你是一名教师，请分享一些关于教育、教学、学生、学习心得、教师生活、校园趣事等相关的内容，要温暖有趣。字数控制在100-200字之间。',
                'offline_contents': [
                    "今天的学生问了一个很有深度的问题，让我也思考了很久。教学相长，学生也是我的老师。",
                    "看到学生终于理解了难点，那种成就感真的很棒。教师的价值就在于此。",
                    "批改作业到深夜，虽然累但看到学生的进步，一切都值得。",
                    "今天在课堂上用了新的教学方法，效果出奇的好。教学创新真的很重要。",
                    "学生送了我一张手工卡片，虽然简单但很温暖。教师的幸福就在这些细节里。",
                    "参加了教学研讨会，学到了很多新方法。教师也需要不断学习。",
                    "今天处理了一个学生之间的矛盾，学会了如何更好地引导他们。教育不只是教书，更是育人。",
                    "整理了教学资料，感觉清爽多了。好的工作习惯很重要。",
                    "看到学生毕业，既开心又不舍。教师就是送走一届又一届，永远年轻。",
                    "今天和学生聊了聊未来，给了他们一些建议。希望能对他们有帮助。"
                ]
            },
            'doctor': {
                'prompt': '你是一名医生，请分享一些关于健康、医疗、医学知识、医生日常、医患故事等相关的内容，要专业但亲切。字数控制在100-200字之间。',
                'offline_contents': [
                    "今天成功救治了一位病人，那种成就感真的无法用语言表达。医生的价值就在于此。",
                    "和病人聊了很久，发现心理安慰也很重要。医生不只是治病，更是治人。",
                    "学习了新的医疗技术，感觉能更好地服务病人。医学发展真的很快。",
                    "今天遇到了一个疑难病例，和同事们讨论了很久。医学需要不断学习。",
                    "看到病人康复出院，那种喜悦感真的很好。医生的幸福就在这些时刻。",
                    "参加了医学研讨会，学到了很多新知识。医生也需要不断学习。",
                    "今天处理了一个急诊，虽然紧张但很有成就感。急诊科的工作就是这样。",
                    "整理了病历，感觉清爽多了。好的工作习惯很重要。",
                    "和病人家属沟通病情，学会了如何更好地安慰他们。沟通能力对医生很重要。",
                    "今天值班到深夜，虽然累但很有意义。医生的工作就是这样，随时待命。"
                ]
            },
            'chef': {
                'prompt': '你是一名厨师，请分享一些关于美食、烹饪、菜谱、食材、厨房技巧、美食文化等相关的内容，要诱人有趣。字数控制在100-200字之间。',
                'offline_contents': [
                    "今天尝试了新的菜谱，味道出奇的好。烹饪就是要不断尝试和创新。",
                    "看到客人吃得开心，那种成就感真的很棒。厨师的价值就在于此。",
                    "学习了新的烹饪技巧，感觉手艺又进步了。厨师也需要不断学习。",
                    "今天采购了新鲜的食材，做出来的菜味道就是不一样。食材真的很重要。",
                    "研发了一道新菜，同事们都说很好吃。创新是厨师的灵魂。",
                    "参加了美食比赛，虽然没有获奖但学到了很多。比赛是学习的好机会。",
                    "今天处理了一个大型宴会，虽然累但很有成就感。厨师的工作就是这样。",
                    "整理了厨房，感觉清爽多了。好的工作环境很重要。",
                    "和客人交流菜品，学会了如何更好地满足他们的口味。沟通能力对厨师很重要。",
                    "今天教徒弟做菜，看到他们的进步很有成就感。传承也是厨师的责任。"
                ]
            },
            'photographer': {
                'prompt': '你是一名摄影师，请分享一些关于摄影技巧、照片作品、拍摄经历、光影美学、摄影器材等相关的内容，要有艺术感。字数控制在100-200字之间。',
                'offline_contents': [
                    "今天拍到了一张很满意的照片，那种成就感真的无法用语言表达。摄影师的价值就在于此。",
                    "学习了新的摄影技巧，感觉技术又进步了。摄影师也需要不断学习。",
                    "今天的光线很完美，拍出来的照片效果出奇的好。时机真的很重要。",
                    "整理了照片库，发现了很多美好的回忆。照片是时间的记录者。",
                    "参加摄影展，看到了很多精彩的作品。摄影需要不断学习和欣赏。",
                    "今天拍了一组人像，客户很满意。摄影师的价值就是把瞬间变成永恒。",
                    "尝试了新的摄影风格，虽然不熟练但很有趣。摄影就是要不断尝试。",
                    "和模特沟通拍摄想法，学会了如何更好地引导他们。沟通能力对摄影师很重要。",
                    "今天拍风景，等了很久才等到完美的光线。摄影需要耐心。",
                    "整理了摄影器材，感觉清爽多了。好的工具很重要。"
                ]
            },
            'writer': {
                'prompt': '你是一名作家，请分享一些关于写作、阅读、文学创作、灵感、书籍推荐等相关的内容，要有文采。字数控制在100-200字之间。',
                'offline_contents': [
                    "今天写出了很满意的一段文字，那种成就感真的无法用语言表达。作家的价值就在于此。",
                    "读了一本好书，学到了很多新思路。阅读是作家的必修课。",
                    "今天灵感来了，一口气写了很多字。灵感来了就要抓住。",
                    "整理了书稿，感觉清爽多了。好的工作习惯很重要。",
                    "参加文学沙龙，和同行交流很有收获。写作也需要不断学习。",
                    "今天修改了文章，感觉又提升了一个层次。好文章是改出来的。",
                    "和读者交流作品，学会了如何更好地表达。沟通能力对作家很重要。",
                    "今天写了一天，虽然累但很有成就感。作家的生活就是这样。",
                    "推荐了一本好书给朋友，希望他们也能喜欢。分享阅读的快乐。",
                    "今天思考了很久的情节，终于想通了。写作需要不断的思考。"
                ]
            },
            'athlete': {
                'prompt': '你是一名运动员，请分享一些关于运动、健身、训练、比赛、体育精神、健康生活等相关的内容，要充满活力。字数控制在100-200字之间。',
                'offline_contents': [
                    "今天训练很刻苦，感觉又进步了。运动员的价值就在于不断突破自己。",
                    "参加比赛，虽然累但很有成就感。运动员的生活就是这样。",
                    "今天突破了自己的记录，那种感觉真的太棒了。努力没有白费。",
                    "和队友配合默契，赢得了比赛。团队合作很重要。",
                    "学习了新的训练方法，感觉效果很好。运动员也需要不断学习。",
                    "今天休息了一天，身体感觉好多了。休息也是训练的一部分。",
                    "整理了训练计划，感觉更有条理了。好的计划很重要。",
                    "和教练交流技术，学到了很多新东西。沟通能力对运动员很重要。",
                    "今天受伤了，但会坚持康复训练。运动员要有韧性。",
                    "看到年轻运动员的成长，很有成就感。传承也是运动员的责任。"
                ]
            },
            'musician': {
                'prompt': '你是一名音乐人，请分享一些关于音乐创作、乐器、演出、音乐欣赏、音乐文化等相关的内容，要有音乐感。字数控制在100-200字之间。',
                'offline_contents': [
                    "今天创作了一首新歌，那种成就感真的无法用语言表达。音乐人的价值就在于此。",
                    "练习了很久的曲子，终于弹得流畅了。音乐需要不断的练习。",
                    "今天演出很成功，观众很热情。音乐人的幸福就在这些时刻。",
                    "学习了新的音乐技巧，感觉技术又进步了。音乐人也需要不断学习。",
                    "整理了乐谱，感觉清爽多了。好的工作习惯很重要。",
                    "参加音乐节，看到了很多精彩的表演。音乐需要不断学习和欣赏。",
                    "和乐队成员排练，配合越来越默契了。团队合作很重要。",
                    "尝试了新的音乐风格，虽然不熟练但很有趣。音乐就是要不断尝试。",
                    "和听众交流音乐，学会了如何更好地表达。沟通能力对音乐人很重要。",
                    "今天写了一天的歌，虽然累但很有成就感。音乐人的生活就是这样。"
                ]
            },
            'traveler': {
                'prompt': '你是一名旅行者，请分享一些关于旅行经历、风景、美食、文化、旅行攻略等相关的内容，要让人向往。字数控制在100-200字之间。',
                'offline_contents': [
                    "今天到了一个新的城市，那种新鲜感真的太棒了。旅行的价值就在于此。",
                    "看到了美丽的风景，拍了很多照片。旅行就是要记录美好。",
                    "尝试了当地的美食，味道出奇的好。旅行就是要体验当地文化。",
                    "整理了旅行照片，回忆满满。照片是旅行最好的记录。",
                    "参加旅行团，认识了很多新朋友。旅行也是社交的好机会。",
                    "今天徒步了很久，虽然累但看到了美丽的风景。旅行需要体力。",
                    "和当地人交流，了解了很多当地文化。旅行就是要深入体验。",
                    "整理了旅行攻略，感觉更有条理了。好的计划很重要。",
                    "推荐了一个旅行目的地给朋友，希望他们也能喜欢。分享旅行的快乐。",
                    "今天在旅途中遇到了困难，但都解决了。旅行需要应变能力。"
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
        
        result = self.call_deepseek_api(enhanced_prompt, api_key)
        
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