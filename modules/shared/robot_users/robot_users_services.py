"""
机器人用户服务层
"""
import random
import datetime
import time
import json
from flask_bcrypt import Bcrypt
from config.database import BaseMySql
from modules.shared.robot_users.robot_users_models import RobotUsersModel
from modules.shared.ai_robot.ai_robot_services import AIRobotService
from modules.shared.ai_robot.ai_personality_generator import AIPersonalityGenerator
from modules.shared.robot_users.robot_evolution_service import RobotEvolutionService
from modules.shared.robot_users.robot_behavior_rules import RobotBehaviorRules
from modules.shared.robot_users.robot_emotion_service import RobotEmotionService
from modules.shared.robot_users.robot_social_behavior import RobotSocialBehaviorService
from modules.shared.robot_users.robot_decision_service import RobotDecisionService
from modules.shared.robot_users.robot_self_awareness import RobotSelfAwarenessService
from modules.shared.robot_users.robot_context_understanding import RobotContextUnderstandingService
from modules.shared.robot_users.robot_learning_adaptation import RobotLearningAdaptationService
from modules.shared.robot_users.industry_expert_service import IndustryExpertService

try:
    from modules.shared.robot_users.robot_learning_service import RobotLearningService
except ImportError:
    import os
    import sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
    from modules.shared.robot_users.robot_learning_service import RobotLearningService

ENHANCED_DECISION_AVAILABLE = None

def _check_enhanced_decision_available():
    global ENHANCED_DECISION_AVAILABLE
    if ENHANCED_DECISION_AVAILABLE is None:
        try:
            from modules.shared.robot_users.enhanced_robot_decision_service import EnhancedRobotDecisionService
            ENHANCED_DECISION_AVAILABLE = True
        except ImportError:
            ENHANCED_DECISION_AVAILABLE = False
    return ENHANCED_DECISION_AVAILABLE


class RobotUsersService:
    """机器人用户业务逻辑服务"""

    def __init__(self):
        self.robot_users_model = RobotUsersModel()
        self.db = BaseMySql()
        self.bcrypt = Bcrypt()
        self.api_key = None
        self.personality_generator = AIPersonalityGenerator()
        self.evolution_service = RobotEvolutionService()
        self.behavior_rules = RobotBehaviorRules()
        
        self.emotion_service = RobotEmotionService()
        self.social_service = RobotSocialBehaviorService()
        self.decision_service = RobotDecisionService()
        self.awareness_service = RobotSelfAwarenessService()
        self.context_service = RobotContextUnderstandingService()
        self.learning_service = RobotLearningAdaptationService()
        self.robot_learning_service = RobotLearningService()
        
        self.enhanced_decision_service = None
        self._enhanced_decision_checked = False
        self.industry_expert_service = IndustryExpertService()
        
        self.professions = {
            'programmer': {
                'name': '程序员',
                'prompt': '你是一名程序员，请分享一些关于编程、技术、代码、软件开发、技术学习、程序员生活等相关的内容，不要太正式，要自然一些，像在朋友圈分享一样'
            },
            'designer': {
                'name': '设计师',
                'prompt': '你是一名设计师，请分享一些关于设计、创意、美学、设计灵感、设计工具、设计师日常等相关的内容，要自然有趣'
            },
            'teacher': {
                'name': '教师',
                'prompt': '你是一名教师，请分享一些关于教育、教学、学生、学习心得、教师生活、校园趣事等相关的内容，要温暖有趣'
            },
            'doctor': {
                'name': '医生',
                'prompt': '你是一名医生，请分享一些关于健康、医疗、医学知识、医生日常、医患故事等相关的内容，要专业但亲切'
            },
            'chef': {
                'name': '厨师',
                'prompt': '你是一名厨师，请分享一些关于美食、烹饪、菜谱、食材、厨房技巧、美食文化等相关的内容，要诱人有趣'
            },
            'photographer': {
                'name': '摄影师',
                'prompt': '你是一名摄影师，请分享一些关于摄影技巧、照片作品、拍摄经历、光影美学、摄影器材等相关的内容，要有艺术感'
            },
            'writer': {
                'name': '作家',
                'prompt': '你是一名作家，请分享一些关于写作、阅读、文学创作、灵感、书籍推荐等相关的内容，要有文采'
            },
            'athlete': {
                'name': '运动员',
                'prompt': '你是一名运动员，请分享一些关于运动、健身、训练、比赛、体育精神、健康生活等相关的内容，要充满活力'
            },
            'musician': {
                'name': '音乐人',
                'prompt': '你是一名音乐人，请分享一些关于音乐创作、乐器、演出、音乐欣赏、音乐文化等相关的内容，要有音乐感'
            },
            'traveler': {
                'name': '旅行者',
                'prompt': '你是一名旅行者，请分享一些关于旅行经历、风景、美食、文化、旅行攻略等相关的内容，要让人向往'
            },
            'model': {
                'name': '模特',
                'prompt': '你是一名模特，请分享你的泳装照片，展现自信和美丽。内容要简洁，主要是展示照片，配以简短的文字说明。'
            },
            'poet': {
                'name': '诗人',
                'prompt': '你是一名诗人，请分享你创作的上联，邀请大家对下联。上联要工整、有意境，符合对联的格律要求。'
            },
            'joke_writer': {
                'name': '笑话作家',
                'prompt': '你是一名笑话作家，请分享有趣的笑话，内容要幽默风趣，让人开怀大笑。笑话要简洁有力，包袱要响。'
            },
            'lifewriter': {
                'name': '生活家',
                'prompt': '你是一名生活家，请分享生活中的小故事，内容要温暖、有趣、有生活气息。故事要短小精悍，能引起共鸣。'
            },
            'cosplayer': {
                'name': 'COSPLAY',
                'prompt': '你是一名COSPLAY爱好者，请分享二次元相关的内容，包括动漫、游戏、角色扮演等。内容要有趣、有活力，展现对二次元文化的热爱。'
            }
        }

    def format_response(self, data=None, message='success', has_more=False):
        """格式化响应"""
        return {
            'code': 0,
            'message': message,
            'data': data,
            'has_more': has_more,
            'success': True
        }

    def _get_enhanced_decision_service(self):
        if not self._enhanced_decision_checked:
            self._enhanced_decision_checked = True
            if _check_enhanced_decision_available():
                try:
                    from modules.shared.robot_users.enhanced_robot_decision_service import EnhancedRobotDecisionService
                    self.enhanced_decision_service = EnhancedRobotDecisionService()
                    print("[机器人服务] 增强决策服务初始化成功")
                except Exception as e:
                    print(f"[机器人服务] 增强决策服务初始化失败: {str(e)}")
        return self.enhanced_decision_service

    def format_error(self, code, message):
        """格式化错误响应"""
        return {
            'code': code,
            'message': message,
            'data': None,
            'success': False
        }

    def create_robot_users(self, count=10):
        """创建机器人用户"""
        created_robots = []
        
        first_names = ['明', '红', '强', '美', '王', '李', '张', '华', '陈', '明', 
                     '刘', '黄', '赵', '周', '吴', '郑', '孙', '林', '何', '高', '马',
                     '杰', '娜', '波', '芳', '军', '燕', '刚', '娟', '伟', '敏',
                     '辉', '婷', '勇', '丽', '涛', '霞', '超', '慧', '鹏', '云']
        
        last_names = ['伟', '芳', '娜', '杰', '强', '敏', '辉', '婷', '勇', '丽', '涛', '霞', '超', '慧', '鹏', '云',
                    '明', '红', '华', '波', '军', '燕', '刚', '娟', '伟', '芳', '娜', '杰', '强', '敏', '辉', '婷']
        
        personalities = ['friendly', 'humorous', 'quiet', 'active', 'thoughtful', 'outgoing', 'calm', 'energetic', 
                     'creative', 'practical', 'optimistic', 'sincere', 'gentle', 'confident', 'humble']
        
        bios = [
            '热爱生活，喜欢分享美好瞬间',
            '喜欢摄影和旅行，记录生活中的点点滴滴',
            '美食爱好者，喜欢探索各种美味',
            '运动达人，享受健康生活',
            '文艺青年，喜欢阅读和写作',
            '技术控，对新鲜事物充满好奇',
            '音乐发烧友，喜欢分享好音乐',
            '电影爱好者，喜欢评论和推荐',
            '户外运动爱好者，喜欢徒步和露营',
            '宠物爱好者，家里有可爱的猫咪',
            '园艺爱好者，喜欢种植花草',
            '烹饪达人，喜欢尝试新菜谱',
            '健身达人，坚持锻炼身体',
            '游戏玩家，喜欢分享游戏心得',
            '时尚达人，关注流行趋势',
            '读书爱好者，喜欢分享读书笔记',
            '摄影爱好者，喜欢拍风景和人像',
            '旅行爱好者，喜欢探索世界',
            '美食博主，喜欢分享食谱'
        ]
        
        used_usernames = set()
        
        for i in range(count):
            max_attempts = 100
            for attempt in range(max_attempts):
                first_name = random.choice(first_names)
                last_name = random.choice(last_names)
                username = f'{first_name}{last_name}'
                
                if username not in used_usernames:
                    used_usernames.add(username)
                    break
            else:
                continue
            
            email = f'{username.lower()}@example.com'
            password = 'robot123456'
            
            is_expert = random.choice([0, 1])
            print(f"[创建机器人] 用户名: {username}, is_expert随机值: {is_expert}")
            
            if is_expert:
                expert_industries = ['tech_ai', 'tech_blockchain', 'tech_cloud', 'tech_mobile', 
                                   'finance_investment', 'finance_bank', 'finance_insurance',
                                   'healthcare_medical', 'healthcare_pharma', 'healthcare_fitness',
                                   'education_k12', 'education_higher', 'education_vocational',
                                   'entertainment_gaming', 'entertainment_film', 'entertainment_music',
                                   'retail_ecommerce', 'retail_fmcg', 'retail_luxury',
                                   'automotive_ev', 'automotive_autonomous',
                                   'real_estate_residential', 'real_estate_commercial',
                                   'energy_renewable', 'energy_traditional',
                                   'manufacturing_smart', 'manufacturing_materials']
                
                industry = random.choice(expert_industries)
                specialty = f'{industry.split("_")[1]}专家'
                expertise_level = random.choice(['junior', 'intermediate', 'expert', 'master'])
                analysis_style = random.choice(['analytical', 'practical', 'visionary', 'educational'])
                
                profession_key = industry
                profession_name = specialty
            else:
                profession_key = random.choice(list(self.professions.keys()))
                profession_name = self.professions[profession_key]['name']
            
            hashed_password = self.bcrypt.generate_password_hash(password).decode('utf-8')
            
            existing_user = self.db.select_one('users', where='username = %s', where_params=(username,))
            if existing_user:
                continue
            
            user_data = {
                'username': username,
                'email': email,
                'password_hash': hashed_password,
                'avatar': f'https://picsum.photos/50',
                'bio': random.choice(bios),
                'location': random.choice(['北京', '上海', '广州', '深圳', '杭州', '成都', '武汉', '西安', '南京', '重庆', '苏州', '天津', '青岛', '大连', '厦门', '长沙', '郑州']),
                'gender': random.choice(['male', 'female', 'other']),
                'created_at': datetime.datetime.now(),
                'updated_at': datetime.datetime.now()
            }
            
            user_id = self.db.insert('users', user_data)
            
            if user_id:
                avatar_url = f'https://picsum.photos/{user_id}'
                self.db.update('users', {'avatar': avatar_url}, where='id = %s', where_params=(user_id,))
            
            personality_config = self.personality_generator.generate_complete_personality(profession_key)
            
            robot_config_data = {
                'robot_id': user_id,
                'robot_name': f'{first_name}',
                'personality': personality_config.get('personality', 'friendly'),
                'profession': profession_key,
                'speaking_style': personality_config.get('speaking_style', 'casual'),
                'emotional_state': personality_config.get('emotional_state', 'neutral'),
                'personality_traits': json.dumps(personality_config.get('personality_traits', {}), ensure_ascii=False),
                'interests': json.dumps(personality_config.get('interests', {}), ensure_ascii=False),
                'activity_level': random.choice(['low', 'medium', 'high']),
                'daily_post_limit': random.randint(1, 2),
                'daily_like_limit': random.randint(15, 25),
                'daily_comment_limit': random.randint(1, 2),
                'daily_follow_limit': random.randint(10, 20),
                'status': 'active'
            }
            
            if is_expert:
                robot_config_data['is_industry_expert'] = 1
                robot_config_data['industry'] = industry
                robot_config_data['specialty'] = specialty
                robot_config_data['expertise_level'] = expertise_level
                robot_config_data['analysis_style'] = analysis_style
                robot_config_data['daily_news_limit'] = random.randint(1, 2)
                print(f"[创建专家] 随机到专家，配置: industry={industry}, specialty={specialty}")
                print(f"[创建专家] robot_config_data完整内容: {robot_config_data}")
            
            result = self.robot_users_model.create_robot_config(robot_config_data)
            print(f"[创建专家] create_robot_config返回结果: {result}")
            
            if is_expert:
                final_config = self.robot_users_model.get_robot_config(user_id)
                print(f"[创建专家] 最终数据库中的配置: {final_config}")
            
            try:
                evolution_data = {
                    'robot_id': user_id,
                    'level': 1,
                    'experience': 0,
                    'total_posts': 0,
                    'total_likes_received': 0,
                    'total_comments_received': 0,
                    'total_interactions': 0,
                    'personality_depth': 1.0,
                    'social_connections': 0,
                    'unique_expressions': 0,
                    'evolution_stage': 'newborn',
                    'created_at': datetime.datetime.now(),
                    'updated_at': datetime.datetime.now()
                }
                
                evolution_id = self.evolution_service.db.insert('robot_evolution', evolution_data)
                
                if evolution_id:
                    print(f"[机器人创建] 成功为机器人 {username} (ID: {user_id}) 创建进化数据 (ID: {evolution_id})")
                else:
                    print(f"[机器人创建] 警告: 为机器人 {username} (ID: {user_id}) 创建进化数据失败")
            except Exception as e:
                print(f"[机器人创建] 错误: 为机器人 {username} (ID: {user_id}) 创建进化数据时出错: {str(e)}")
            
            try:
                memory_id = self.robot_learning_service.add_learning(
                    robot_id=user_id,
                    learning_type='post',
                    content=f'我是{first_name}，一个{profession_name}，刚刚加入这个平台，很高兴认识大家！',
                    source_type='initialization',
                    emotion='happy',
                    importance=8
                )
                
                if memory_id:
                    print(f"[机器人创建] 成功为机器人 {username} (ID: {user_id}) 创建初始记忆 (ID: {memory_id})")
                else:
                    print(f"[机器人创建] 警告: 为机器人 {username} (ID: {user_id}) 创建初始记忆失败")
            except Exception as e:
                print(f"[机器人创建] 错误: 为机器人 {username} (ID: {user_id}) 创建初始记忆时出错: {str(e)}")
            
            try:
                learning_id = self.robot_learning_service.add_learning(
                    robot_id=user_id,
                    learning_type='exploration',
                    content=f'加入平台，开始探索',
                    source_type='initialization',
                    emotion='happy',
                    importance=7
                )
                
                if learning_id:
                    print(f"[机器人创建] 成功为机器人 {username} (ID: {user_id}) 创建初始学习记录 (ID: {learning_id})")
                else:
                    print(f"[机器人创建] 警告: 为机器人 {username} (ID: {user_id}) 创建初始学习记录失败")
            except Exception as e:
                print(f"[机器人创建] 错误: 为机器人 {username} (ID: {user_id}) 创建初始学习记录时出错: {str(e)}")
            
            robot_info = {
                'user_id': user_id,
                'username': username,
                'email': email,
                'password': password
            }
            
            if is_expert:
                robot_info['is_industry_expert'] = 1
                robot_info['industry'] = industry
                robot_info['specialty'] = specialty
                robot_info['expertise_level'] = expertise_level
                robot_info['analysis_style'] = analysis_style
            
            created_robots.append(robot_info)
        
        return self.format_response(
            message=f'成功创建{count}个机器人用户',
            data={'robots': created_robots}
        )

    def get_daily_post_count(self, robot_id):
        """获取今日发动态数量"""
        today = datetime.datetime.now().date()
        stats = self.robot_users_model.get_daily_stats(robot_id, today)
        return stats['posts_count'] if stats else 0

    def get_daily_like_count(self, robot_id):
        """获取今日点赞数量"""
        today = datetime.datetime.now().date()
        stats = self.robot_users_model.get_daily_stats(robot_id, today)
        return stats['likes_count'] if stats else 0

    def get_daily_comment_count(self, robot_id):
        """获取今日评论数量"""
        today = datetime.datetime.now().date()
        stats = self.robot_users_model.get_daily_stats(robot_id, today)
        return stats['comments_count'] if stats else 0

    def can_post_today(self, robot_config):
        """检查今天是否还能发动态"""
        today = datetime.datetime.now().date()
        stats = self.robot_users_model.get_daily_stats(robot_config['robot_id'], today)
        current_count = stats['posts_count'] if stats else 0
        return current_count < robot_config['daily_post_limit']

    def can_like_today(self, robot_config):
        """检查今天是否还能点赞"""
        today = datetime.datetime.now().date()
        stats = self.robot_users_model.get_daily_stats(robot_config['robot_id'], today)
        current_count = stats['likes_count'] if stats else 0
        return current_count < robot_config['daily_like_limit']

    def can_comment_today(self, robot_config):
        """检查今天是否还能评论"""
        today = datetime.datetime.now().date()
        stats = self.robot_users_model.get_daily_stats(robot_config['robot_id'], today)
        current_count = stats['comments_count'] if stats else 0
        return current_count < robot_config['daily_comment_limit']

    def can_follow_today(self, robot_config):
        """检查今天是否还能关注"""
        today = datetime.datetime.now().date()
        stats = self.robot_users_model.get_daily_stats(robot_config['robot_id'], today)
        current_count = stats['follows_count'] if stats else 0
        return current_count < robot_config['daily_follow_limit']

    def post_mood(self, robot_config, api_key):
        """发布动态 - 使用增强的AI能力"""
        if not self.can_post_today(robot_config):
            return {'success': False, 'message': '今日发动态数量已达上限'}
        
        ai_service = AIRobotService()
        
        try:
            # 优先使用增强决策服务
            if self._get_enhanced_decision_service():
                decision = self._get_enhanced_decision_service().make_enhanced_posting_decision(
                    robot_config['robot_id'], robot_config
                )
            else:
                decision = self.decision_service.make_posting_decision(robot_config['robot_id'])
            
            if decision['action'] == 'wait':
                return {'success': False, 'message': f'暂时不发帖: {decision["reason"]}'}
            
            emotional_state = self.emotion_service.get_current_emotional_state(robot_config['robot_id'])
            
            # 使用增强的上下文生成内容
            generation_result = ai_service.generate_human_post(api_key, robot_config)
            
            if not generation_result['success']:
                self.robot_users_model.log_activity(
                    robot_config['robot_id'],
                    'post',
                    content='',
                    status='failed',
                    error_message=generation_result.get('error')
                )
                return {'success': False, 'message': f'生成内容失败: {generation_result.get("error")}'}
            
            mood_data = {
                'user_id': robot_config['robot_id'],
                'content': generation_result['content'],
                'created_at': datetime.datetime.now(),
                'updated_at': datetime.datetime.now()
            }
            
            # 检查机器人职业，如果是模特则获取泳装图地址
            if robot_config.get('profession') == 'model':
                images = ai_service.get_swimsuit_image_url()
                if images:
                    mood_data['images'] = images
            
            mood_id = self.db.insert('mood', mood_data)
            
            today = datetime.datetime.now().date()
            self.robot_users_model.increment_daily_stat(
                robot_config['robot_id'],
                today,
                'posts_count'
            )
            
            self.robot_users_model.log_activity(
                robot_config['robot_id'],
                'post',
                target_id=mood_id,
                content=generation_result['content'],
                status='success'
            )
            
            self.robot_users_model.update_last_post_time(robot_config['robot_id'])
            
            new_emotional_state = ai_service.analyze_post_emotion(generation_result['content'], api_key)
            self.robot_users_model.update_emotional_state(robot_config['robot_id'], new_emotional_state)
            
            self.emotion_service.update_emotional_state(
                robot_config['robot_id'],
                'posted_content',
                {'content': generation_result['content'], 'decision': decision}
            )
            
            # 使用增强的学习能力
            if self._get_enhanced_decision_service():
                learning_result = self._get_enhanced_decision_service().learn_from_interaction(
                    robot_config['robot_id'],
                    'post',
                    {
                        'content': generation_result['content'],
                        'emotion': new_emotional_state,
                        'decision': decision,
                        'timestamp': datetime.datetime.now()
                    }
                )
                if learning_result['success']:
                    print(f"[增强机器人] 发帖学习成功: {learning_result['learned_features']}")
            
            evolution_info = self.evolution_service.get_evolution_info(robot_config['robot_id'])
            if evolution_info:
                self.evolution_service.add_memory(
                    robot_id=robot_config['robot_id'],
                    memory_type='post',
                    content=generation_result['content'],
                    target_id=mood_id,
                    emotion=new_emotional_state,
                    importance=5
                )
                
                self.evolution_service.update_stats(
                    robot_id=robot_config['robot_id'],
                    posts=1
                )
                
                evolution_result = self.evolution_service.check_evolution(robot_config['robot_id'])
                if evolution_result and evolution_result.get('evolved'):
                    print(f"[机器人进化] 机器人 {robot_config['robot_name']} 进化到等级 {evolution_result['new_level']}，阶段 {evolution_result['new_stage']}")
            
            try:
                ai_service.learn_from_content(robot_config['robot_id'], generation_result['content'])
                print(f"[AI机器人] 从发布的内容中学习")
            except Exception as e:
                print(f"[AI机器人] 学习失败: {e}")
            
            self.learning_service.record_learning_experience(
                robot_config['robot_id'],
                {
                    'action': 'post',
                    'result': 'success',
                    'content': generation_result['content'],
                    'emotion': new_emotional_state,
                    'learning_type': 'positive_reinforcement',
                    'importance': 6
                }
            )
            
            return {
                'success': True,
                'mood_id': mood_id,
                'content': generation_result['content'],
                'message': '动态发布成功',
                'new_emotional_state': new_emotional_state,
                'decision': decision
            }
            
        except Exception as e:
            self.robot_users_model.log_activity(
                robot_config['robot_id'],
                'post',
                content='',
                status='failed',
                error_message=str(e)
            )
            return {'success': False, 'message': f'发布动态失败: {str(e)}'}

    def like_mood(self, robot_config, mood_id):
        """点赞动态 - 使用增强的AI能力"""
        if not self.can_like_today(robot_config):
            return {'success': False, 'message': '今日点赞数量已达上限'}
        
        mood = self.db.select_one('mood', where='id = %s', where_params=(mood_id,))
        if not mood:
            return {'success': False, 'message': '动态不存在'}
        
        if mood['user_id'] == robot_config['robot_id']:
            return {'success': False, 'message': '不能给自己的动态点赞'}
        
        existing_like = self.db.select_one(
            'mood_likes',
            where='mood_id = %s AND user_id = %s',
            where_params=(mood_id, robot_config['robot_id'])
        )
        
        if existing_like:
            return {'success': False, 'message': '已经点赞过了'}
        
        # 优先使用增强决策服务
        if self._get_enhanced_decision_service():
            interaction_decision = self._get_enhanced_decision_service().make_enhanced_liking_decision(
                robot_config['robot_id'],
                mood['content'],
                mood['user_id'],
                robot_config
            )
        else:
            interaction_decision = self.decision_service.make_interaction_decision(
                robot_config['robot_id'],
                mood['user_id'],
                'post'
            )
        
        if interaction_decision['action'] == 'skip':
            return {'success': False, 'message': f'暂时不互动: {interaction_decision["reason"]}'}
        
        try:
            self.db.insert(
                'mood_likes',
                {
                    'mood_id': mood_id,
                    'user_id': robot_config['robot_id'],
                    'created_at': datetime.datetime.now()
                }
            )
            
            self.db.increment('mood', 'likes', where='id = %s', where_params=(mood_id,))
            
            today = datetime.datetime.now().date()
            self.robot_users_model.increment_daily_stat(
                robot_config['robot_id'],
                today,
                'likes_count'
            )
            
            self.robot_users_model.log_activity(
                robot_config['robot_id'],
                'like',
                target_id=mood_id,
                status='success'
            )
            
            self.robot_users_model.update_last_like_time(robot_config['robot_id'])
            
            self.evolution_service.build_relationship(
                robot_id=robot_config['robot_id'],
                target_user_id=mood['user_id'],
                relationship_type='frequent_interact'
            )
            
            self.emotion_service.update_emotional_state(
                robot_config['robot_id'],
                'received_like',
                {'target_user_id': mood['user_id'], 'decision': interaction_decision}
            )
            
            # 使用增强的学习能力
            if self.enhanced_decision_service:
                learning_result = self.enhanced_decision_service.learn_from_interaction(
                    robot_config['robot_id'],
                    'like',
                    {
                        'target_user_id': mood['user_id'],
                        'mood_content': mood['content'],
                        'decision': interaction_decision,
                        'timestamp': datetime.datetime.now()
                    }
                )
                if learning_result['success']:
                    print(f"[增强机器人] 点赞学习成功: {learning_result['learned_features']}")
            
            return {
                'success': True,
                'message': '点赞成功',
                'decision': interaction_decision
            }
            
        except Exception as e:
            self.robot_users_model.log_activity(
                robot_config['robot_id'],
                'like',
                target_id=mood_id,
                status='failed',
                error_message=str(e)
            )
            return {'success': False, 'message': f'点赞失败: {str(e)}'}

    def comment_mood(self, robot_config, mood_id, content):
        """评论动态 - 使用增强的AI能力"""
        if not self.can_comment_today(robot_config):
            return {'success': False, 'message': '今日评论数量已达上限'}
        
        mood = self.db.select_one('mood', where='id = %s', where_params=(mood_id,))
        if not mood:
            return {'success': False, 'message': '动态不存在'}
        
        if mood['user_id'] == robot_config['robot_id']:
            return {'success': False, 'message': '不能给自己的动态评论'}
        
        # 优先使用增强决策服务
        if self._get_enhanced_decision_service():
            interaction_decision = self._get_enhanced_decision_service().make_enhanced_commenting_decision(
                robot_config['robot_id'],
                mood['content'],
                mood['user_id'],
                robot_config
            )
        else:
            interaction_decision = self.decision_service.make_interaction_decision(
                robot_config['robot_id'],
                mood['user_id'],
                'comment'
            )
        
        if interaction_decision['action'] == 'skip':
            return {'success': False, 'message': f'暂时不互动: {interaction_decision["reason"]}'}
        
        context_analysis = self.context_service.analyze_conversation_context(
            robot_config['robot_id'],
            mood['content']
        )
        
        ai_service = AIRobotService()
        
        try:
            # 使用增强的上下文生成评论
            comment_result = ai_service.generate_insightful_comment(
                self.api_key if hasattr(self, 'api_key') else None, 
                mood['content'], 
                robot_config,
                context_analysis=context_analysis
            )
            
            if not comment_result['success']:
                self.robot_users_model.log_activity(
                    robot_config['robot_id'],
                    'comment',
                    target_id=mood_id,
                    content='',
                    status='failed',
                    error_message=comment_result.get('error')
                )
                return {'success': False, 'message': f'生成评论失败: {comment_result.get("error")}'}
            
            comment_data = {
                'mood_id': mood_id,
                'user_id': robot_config['robot_id'],
                'content': comment_result['content'],
                'created_at': datetime.datetime.now()
            }
            
            comment_id = self.db.insert('mood_comments', comment_data)
            self.db.increment('mood', 'comments', where='id = %s', where_params=(mood_id,))
            
            today = datetime.datetime.now().date()
            self.robot_users_model.increment_daily_stat(
                robot_config['robot_id'],
                today,
                'comments_count'
            )
            
            self.robot_users_model.log_activity(
                robot_config['robot_id'],
                'comment',
                target_id=mood_id,
                content=content,
                status='success'
            )
            
            self.robot_users_model.update_last_comment_time(robot_config['robot_id'])
            
            self.evolution_service.build_relationship(
                robot_id=robot_config['robot_id'],
                target_user_id=mood['user_id'],
                relationship_type='frequent_interact'
            )
            
            self.emotion_service.update_emotional_state(
                robot_config['robot_id'],
                'commented_on_post',
                {
                    'target_user_id': mood['user_id'],
                    'decision': interaction_decision,
                    'context': context_analysis
                }
            )
            
            # 使用增强的学习能力
            if self.enhanced_decision_service:
                learning_result = self.enhanced_decision_service.learn_from_interaction(
                    robot_config['robot_id'],
                    'comment',
                    {
                        'target_user_id': mood['user_id'],
                        'mood_content': mood['content'],
                        'comment_content': comment_result['content'],
                        'decision': interaction_decision,
                        'context': context_analysis,
                        'timestamp': datetime.datetime.now()
                    }
                )
                if learning_result['success']:
                    print(f"[增强机器人] 评论学习成功: {learning_result['learned_features']}")
            
            return {
                'success': True,
                'comment_id': comment_id,
                'message': '评论成功',
                'decision': interaction_decision,
                'context': context_analysis
            }
            
        except Exception as e:
            self.robot_users_model.log_activity(
                robot_config['robot_id'],
                'comment',
                target_id=mood_id,
                content=content,
                status='failed',
                error_message=str(e)
            )
            return {'success': False, 'message': f'评论失败: {str(e)}'}

    def follow_user(self, robot_config, target_user_id):
        """关注用户"""
        if not self.can_follow_today(robot_config):
            return {'success': False, 'message': '今日关注数量已达上限'}
        
        if robot_config['robot_id'] == target_user_id:
            return {'success': False, 'message': '不能关注自己'}
        
        existing = self.db.select_one(
            'user_follows',
            where='user_id = %s AND following_id = %s',
            where_params=(robot_config['robot_id'], target_user_id)
        )
        
        if existing:
            return {'success': False, 'message': '已经关注过了'}
        
        try:
            follow_data = {
                'user_id': robot_config['robot_id'],
                'following_id': target_user_id,
                'created_at': datetime.datetime.now()
            }
            
            self.db.insert('user_follows', follow_data)
            
            today = datetime.datetime.now().date()
            self.robot_users_model.increment_daily_stat(
                robot_config['robot_id'],
                today,
                'follows_count'
            )
            
            self.robot_users_model.log_activity(
                robot_config['robot_id'],
                'follow',
                target_id=target_user_id,
                status='success'
            )
            
            self.robot_users_model.update_last_follow_time(robot_config['robot_id'])
            
            return {'success': True, 'message': '关注成功'}
            
        except Exception as e:
            self.robot_users_model.log_activity(
                robot_config['robot_id'],
                'follow',
                target_id=target_user_id,
                status='failed',
                error_message=str(e)
            )
            return {'success': False, 'message': f'关注失败: {str(e)}'}

    def send_friend_request(self, robot_config, target_user_id):
        """发送好友请求 - 使用增强的AI能力"""
        if robot_config['robot_id'] == target_user_id:
            return {'success': False, 'message': '不能添加自己为好友'}
        
        existing = self.db.select_one(
            'user_friends',
            where='(user_id = %s AND friend_id = %s) OR (user_id = %s AND friend_id = %s)',
            where_params=(robot_config['robot_id'], target_user_id, target_user_id, robot_config['robot_id'])
        )
        
        if existing:
            return {'success': False, 'message': '已经是好友或已发送请求'}
        
        # 优先使用增强决策服务
        if self._get_enhanced_decision_service():
            friend_decision = self._get_enhanced_decision_service().make_enhanced_friend_request_decision(
                robot_config['robot_id'],
                target_user_id,
                robot_config
            )
        else:
            friend_decision = {'action': 'send_request', 'confidence': 0.5, 'reason': '基础决策'}
        
        if friend_decision['action'] == 'skip':
            return {'success': False, 'message': f'暂不发送好友请求: {friend_decision["reason"]}'}
        
        try:
            # 使用增强的决策生成好友请求消息
            friend_message = friend_decision.get('message', '你好，想和你成为好友')
            
            self.db.insert(
                'user_friends',
                {
                    'user_id': robot_config['robot_id'],
                    'friend_id': target_user_id,
                    'status': 'pending',
                    'message': friend_message,
                    'created_at': datetime.datetime.now()
                }
            )
            
            today = datetime.datetime.now().date()
            self.robot_users_model.increment_daily_stat(
                robot_config['robot_id'],
                today,
                'friends_added'
            )
            
            self.robot_users_model.log_activity(
                robot_config['robot_id'],
                'add_friend',
                target_id=target_user_id,
                status='success'
            )
            
            self.robot_users_model.update_last_friend_action_time(robot_config['robot_id'])
            
            # 使用增强的学习能力
            if self.enhanced_decision_service:
                learning_result = self.enhanced_decision_service.learn_from_interaction(
                    robot_config['robot_id'],
                    'add_friend',
                    {
                        'target_user_id': target_user_id,
                        'decision': friend_decision,
                        'message': friend_message,
                        'timestamp': datetime.datetime.now()
                    }
                )
                if learning_result['success']:
                    print(f"[增强机器人] 加好友学习成功: {learning_result['learned_features']}")
            
            return {
                'success': True,
                'message': '好友请求已发送',
                'decision': friend_decision
            }
            
        except Exception as e:
            self.robot_users_model.log_activity(
                robot_config['robot_id'],
                'add_friend',
                target_id=target_user_id,
                status='failed',
                error_message=str(e)
            )
            return {'success': False, 'message': f'发送好友请求失败: {str(e)}'}

    def accept_friend_request(self, robot_config, request_id):
        """接受好友请求"""
        request = self.db.select_one(
            'user_friends',
            where='id = %s AND friend_id = %s AND status = %s',
            where_params=(request_id, robot_config['robot_id'], 'pending')
        )
        
        if not request:
            return {'success': False, 'message': '好友请求不存在'}
        
        try:
            self.db.update(
                'user_friends',
                {'status': 'accepted'},
                where='id = %s',
                where_params=(request_id,)
            )
            
            today = datetime.datetime.now().date()
            self.robot_users_model.increment_daily_stat(
                robot_config['robot_id'],
                today,
                'friends_accepted'
            )
            
            self.robot_users_model.log_activity(
                robot_config['robot_id'],
                'accept_friend',
                target_id=request['user_id'],
                status='success'
            )
            
            self.robot_users_model.update_last_friend_action_time(robot_config['robot_id'])
            
            return {'success': True, 'message': '好友请求已接受'}
            
        except Exception as e:
            self.robot_users_model.log_activity(
                robot_config['robot_id'],
                'accept_friend',
                target_id=request['user_id'],
                status='failed',
                error_message=str(e)
            )
            return {'success': False, 'message': f'接受好友请求失败: {str(e)}'}

    def get_all_users(self):
        """获取所有用户"""
        return self.db.query('SELECT id, username, avatar FROM users WHERE id > 0 LIMIT 100')

    def get_random_mood(self, exclude_user_id=None):
        """获取随机动态"""
        query = 'SELECT * FROM mood'
        params = []
        
        if exclude_user_id:
            query += ' WHERE user_id != %s'
            params.append(exclude_user_id)
        
        query += ' ORDER BY RAND() LIMIT 1'
        
        return self.db.query_one(query, tuple(params))

    def get_recent_moods(self, limit=10, exclude_user_id=None):
        """获取最近的动态"""
        query = 'SELECT * FROM mood'
        params = []
        
        if exclude_user_id:
            query += ' WHERE user_id != %s'
            params.append(exclude_user_id)
        
        query += ' ORDER BY created_at DESC LIMIT %s'
        params.append(limit)
        
        return self.db.query(query, tuple(params))

    def get_pending_friend_requests(self, robot_user_id):
        """获取待处理的好友请求"""
        return self.db.select(
            'user_friends',
            where='friend_id = %s AND status = %s',
            where_params=(robot_user_id, 'pending'),
            order_by='created_at DESC'
        )

    def get_comment_templates(self):
        """获取评论模板"""
        return [
            '说得真好！',
            '完全赞同你的观点',
            '这个想法很棒',
            '非常有道理',
            '学到了很多',
            '太有共鸣了',
            '写得真好',
            '感谢分享',
            '支持你！',
            '继续加油',
            '这个观点很有意思',
            '深有同感',
            '说得对',
            '好文！',
            '受教了',
            '非常有帮助',
            '说出了我的心声',
            '赞同',
            '很有道理',
            '继续努力'
        ]

    def control_robot(self, robot_id, action):
        """控制机器人状态（暂停/恢复）"""
        try:
            robot = self.robot_users_model.get_robot_config(robot_id)
            if not robot:
                return self.format_error(404, f'机器人ID {robot_id} 不存在')
            
            new_status = 'paused' if action == 'pause' else 'active'
            result = self.robot_users_model.update_robot_status(robot_id, new_status)
            
            if result:
                return self.format_response(
                    message=f'机器人已{action}成功',
                    data={'robot_id': robot_id, 'status': new_status}
                )
            else:
                return self.format_error(500, f'更新机器人状态失败')
        except Exception as e:
            return self.format_error(500, f'控制机器人时出错: {str(e)}')

    def create_industry_experts(self, expert_configs):
        """创建行业专家机器人"""
        try:
            return self.industry_expert_service.create_industry_experts(expert_configs)
        except Exception as e:
            return self.format_error(500, f'创建行业专家失败: {str(e)}')

    def fetch_expert_news(self, robot_id, api_key):
        """为专家获取行业资讯"""
        try:
            robot_config = self.robot_users_model.get_robot_config(robot_id)
            if not robot_config:
                return self.format_error(404, f'机器人ID {robot_id} 不存在')
            
            if not robot_config.get('is_industry_expert'):
                return self.format_error(400, f'机器人ID {robot_id} 不是行业专家')
            
            result = self.industry_expert_service.fetch_industry_news(robot_config, api_key)
            
            if result['success']:
                return self.format_response(
                    message=f'成功获取{result["news_count"]}条资讯',
                    data=result
                )
            else:
                return self.format_error(500, result.get('error', '获取资讯失败'))
        except Exception as e:
            return self.format_error(500, f'获取资讯失败: {str(e)}')

    def analyze_expert_news(self, robot_id, news_id, api_key):
        """分析资讯并生成专家见解"""
        try:
            robot_config = self.robot_users_model.get_robot_config(robot_id)
            if not robot_config:
                return self.format_error(404, f'机器人ID {robot_id} 不存在')
            
            if not robot_config.get('is_industry_expert'):
                return self.format_error(400, f'机器人ID {robot_id} 不是行业专家')
            
            result = self.industry_expert_service.analyze_news(news_id, robot_config, api_key)
            
            if result['success']:
                return self.format_response(
                    message='分析成功',
                    data=result
                )
            else:
                return self.format_error(500, result.get('error', '分析失败'))
        except Exception as e:
            return self.format_error(500, f'分析失败: {str(e)}')

    def create_expert_post(self, robot_id, analysis_id, api_key):
        """基于分析创建专家动态"""
        try:
            robot_config = self.robot_users_model.get_robot_config(robot_id)
            if not robot_config:
                return self.format_error(404, f'机器人ID {robot_id} 不存在')
            
            if not robot_config.get('is_industry_expert'):
                return self.format_error(400, f'机器人ID {robot_id} 不是行业专家')
            
            result = self.industry_expert_service.create_expert_post(analysis_id, robot_config, api_key)
            
            if result['success']:
                return self.format_response(
                    message='动态创建成功',
                    data=result
                )
            else:
                return self.format_error(500, result.get('error', '创建动态失败'))
        except Exception as e:
            return self.format_error(500, f'创建动态失败: {str(e)}')

    def get_expert_statistics(self, robot_id):
        """获取专家统计信息"""
        try:
            robot_config = self.robot_users_model.get_robot_config(robot_id)
            if not robot_config:
                return self.format_error(404, f'机器人ID {robot_id} 不存在')
            
            if not robot_config.get('is_industry_expert'):
                return self.format_error(400, f'机器人ID {robot_id} 不是行业专家')
            
            result = self.industry_expert_service.get_expert_statistics(robot_id)
            
            if result['success']:
                return self.format_response(
                    message='获取统计信息成功',
                    data=result
                )
            else:
                return self.format_error(500, result.get('error', '获取统计信息失败'))
        except Exception as e:
            return self.format_error(500, f'获取统计信息失败: {str(e)}')

    def get_industry_experts(self):
        """获取所有行业专家"""
        try:
            experts = self.robot_users_model.get_industry_experts()
            
            today = datetime.datetime.now().date()
            
            for expert in experts:
                stats = self.robot_users_model.get_daily_stats(expert['robot_id'], today)
                
                expert['today_posts'] = stats['posts_count'] if stats else 0
                expert['today_likes'] = stats['likes_count'] if stats else 0
                expert['today_comments'] = stats['comments_count'] if stats else 0
                expert['today_news_fetched'] = stats.get('news_fetched', 0) if stats else 0
                expert['today_news_analyzed'] = stats.get('news_analyzed', 0) if stats else 0
            
            return self.format_response(
                message='获取专家列表成功',
                data={
                    'experts': experts,
                    'total': len(experts)
                }
            )
        except Exception as e:
            return self.format_error(500, f'获取专家列表失败: {str(e)}')

    def get_industries(self):
        """获取所有行业分类"""
        try:
            industries = self.robot_users_model.get_all_industries()
            
            return self.format_response(
                message='获取行业列表成功',
                data={
                    'industries': industries,
                    'total': len(industries)
                }
            )
        except Exception as e:
            return self.format_error(500, f'获取行业列表失败: {str(e)}')
