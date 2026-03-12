"""
机器人用户调度器
"""
import random
import time
import threading
import datetime
from modules.shared.robot_users.robot_users_services import RobotUsersService


class RobotUsersScheduler:
    """机器人用户调度器"""

    def __init__(self):
        self.service = RobotUsersService()
        self.running = False
        self.thread = None
        self.api_key = None
        self.last_reset_date = None
        self.last_reflection_date = None
        self.last_learning_date = None

    def start(self, api_key):
        """启动调度器"""
        if self.running:
            return {'success': False, 'message': '调度器已在运行'}
        
        self.api_key = api_key
        self.running = True
        self.service.api_key = api_key
        self.thread = threading.Thread(target=self._run_scheduler, daemon=True)
        self.thread.start()
        
        return {'success': True, 'message': '调度器已启动'}

    def stop(self):
        """停止调度器"""
        if not self.running:
            return {'success': False, 'message': '调度器未运行'}
        
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        
        return {'success': True, 'message': '调度器已停止'}

    def is_running(self):
        """检查调度器是否运行中"""
        return self.running

    def _check_and_reset_daily_limits(self):
        """检查并重置每日限制（每天早上8点）"""
        now = datetime.datetime.now()
        current_date = now.date()
        current_hour = now.hour
        
        if self.last_reset_date is None:
            self.last_reset_date = current_date
            return
        
        if self.last_reset_date != current_date and current_hour >= 8:
            print(f"[{now.strftime('%Y-%m-%d %H:%M:%S')}] 每日重置：重置所有机器人的每日限制")
            self._reset_daily_limits(current_date)
            self.last_reset_date = current_date

    def _reset_daily_limits(self, reset_date):
        """重置所有机器人的每日限制"""
        try:
            robots = self.service.robot_users_model.get_all_active_robots()
            
            for robot in robots:
                daily_stats = self.service.robot_users_model.get_daily_stats(robot['robot_id'], reset_date)
                if daily_stats:
                    self.service.robot_users_model.delete_daily_stats(robot['robot_id'], reset_date)
            
            print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 已重置 {len(robots)} 个机器人的每日限制")
        except Exception as e:
            print(f"重置每日限制时出错: {str(e)}")

    def _run_scheduler(self):
        """运行调度器主循环"""
        while self.running:
            try:
                self._check_and_reset_daily_limits()
                self._check_and_perform_reflection()
                self._check_and_perform_learning()
                
                robots = self.service.robot_users_model.get_all_active_robots()
                
                if not robots:
                    time.sleep(60)
                    continue
                
                for robot in robots:
                    if not self.running:
                        break
                    
                    try:
                        self._process_robot(robot)
                    except Exception as e:
                        print(f"处理机器人 {robot['username']} 时出错: {str(e)}")
                    
                    time.sleep(random.uniform(1, 3))
                
                sleep_time = random.randint(30, 60)
                time.sleep(sleep_time)
                
            except Exception as e:
                print(f"调度器运行出错: {str(e)}")
                time.sleep(60)

    def _process_robot(self, robot):
        """处理单个机器人"""
        robot_config = self.service.robot_users_model.get_robot_config(robot['robot_id'])
        
        if not robot_config:
            return
        
        is_industry_expert = robot_config.get('is_industry_expert', 0)
        
        if is_industry_expert:
            self._process_industry_expert(robot, robot_config)
        else:
            self._process_normal_robot(robot, robot_config)

    def _process_normal_robot(self, robot, robot_config):
        """处理普通机器人"""
        activity_level = robot_config.get('activity_level', 'medium')
        
        if activity_level == 'low':
            activity_chance = 0.3
        elif activity_level == 'medium':
            activity_chance = 0.5
        else:
            activity_chance = 0.7
        
        if random.random() > activity_chance:
            return
        
        activities = []
        
        if self.service.can_post_today(robot_config):
            activities.append('post')
        
        if self.service.can_like_today(robot_config):
            activities.append('like')
        
        if self.service.can_comment_today(robot_config):
            activities.append('comment')
        
        if self.service.can_follow_today(robot_config):
            activities.append('follow')
        
        activities.append('friend')
        
        if not activities:
            return
        
        activity = random.choice(activities)
        
        if activity == 'post':
            self._handle_post(robot, robot_config)
        elif activity == 'like':
            self._handle_like(robot, robot_config)
        elif activity == 'comment':
            self._handle_comment(robot, robot_config)
        elif activity == 'follow':
            self._handle_follow(robot, robot_config)
        elif activity == 'friend':
            self._handle_friend(robot, robot_config)

    def _process_industry_expert(self, robot, robot_config):
        """处理行业专家机器人"""
        activity_level = robot_config.get('activity_level', 'medium')
        
        if activity_level == 'low':
            activity_chance = 0.3
        elif activity_level == 'medium':
            activity_chance = 0.5
        else:
            activity_chance = 0.7
        
        if random.random() > activity_chance:
            return
        
        daily_news_limit = robot_config.get('daily_news_limit', 5)
        today = datetime.datetime.now().date()
        daily_stats = self.service.robot_users_model.get_daily_stats(robot['robot_id'], today)
        
        news_fetched_today = daily_stats.get('news_fetched', 0) if daily_stats else 0
        news_analyzed_today = daily_stats.get('news_analyzed', 0) if daily_stats else 0
        
        pending_news = self.service.robot_users_model.get_pending_news(robot['robot_id'], limit=10)
        
        activities = []
        
        if news_fetched_today < daily_news_limit:
            activities.append('fetch_news')
        
        if pending_news and news_analyzed_today < daily_news_limit:
            activities.append('analyze_news')
        
        if pending_news:
            for news in pending_news:
                analysis = self.service.robot_users_model.get_analysis_by_news_id(news['id'])
                if analysis and analysis['status'] == 'analyzed' and not analysis.get('post_id'):
                    activities.append('create_post')
                    break
        
        if not activities:
            activities.append('normal_activity')
        
        activity = random.choice(activities)
        
        if activity == 'fetch_news':
            self._handle_fetch_news(robot, robot_config)
        elif activity == 'analyze_news':
            self._handle_analyze_news(robot, robot_config, pending_news)
        elif activity == 'create_post':
            self._handle_create_expert_post(robot, robot_config, pending_news)
        elif activity == 'normal_activity':
            self._process_normal_robot(robot, robot_config)

    def _handle_fetch_news(self, robot, robot_config):
        """处理获取资讯"""
        result = self.service.fetch_expert_news(robot['robot_id'], self.api_key)
        
        if result['success']:
            print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 专家 {robot['username']} 获取了 {result['data']['news_count']} 条资讯")
        else:
            print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 专家 {robot['username']} 获取资讯失败: {result['message']}")

    def _handle_analyze_news(self, robot, robot_config, pending_news):
        """处理分析资讯"""
        if not pending_news:
            return
        
        news_to_analyze = pending_news[0]
        result = self.service.analyze_expert_news(robot['robot_id'], news_to_analyze['id'], self.api_key)
        
        if result['success']:
            print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 专家 {robot['username']} 分析了资讯: {news_to_analyze['news_title'][:50]}...")
        else:
            print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 专家 {robot['username']} 分析资讯失败: {result['message']}")

    def _handle_create_expert_post(self, robot, robot_config, pending_news):
        """处理创建专家动态"""
        if not pending_news:
            return
        
        for news in pending_news:
            analysis = self.service.robot_users_model.get_analysis_by_news_id(news['id'])
            if analysis and analysis['status'] == 'analyzed' and not analysis.get('post_id'):
                result = self.service.create_expert_post(robot['robot_id'], analysis['id'], self.api_key)
                
                if result['success']:
                    print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 专家 {robot['username']} 发布了专家动态")
                else:
                    print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 专家 {robot['username']} 发布专家动态失败: {result['message']}")
                break

    def _handle_post(self, robot, robot_config):
        """处理发动态"""
        result = self.service.post_mood(robot_config, self.api_key)
        
        if result['success']:
            print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {robot['username']} 发布了动态: {result['content'][:50]}...")
        else:
            print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {robot['username']} 发动态失败: {result['message']}")

    def _handle_like(self, robot, robot_config):
        """处理点赞"""
        mood = self.service.get_random_mood(exclude_user_id=robot['id'])
        
        if not mood:
            return
        
        result = self.service.like_mood(robot_config, mood['id'])
        
        if result['success']:
            print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {robot['username']} 点赞了动态 {mood['id']}")
        else:
            print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {robot['username']} 点赞失败: {result['message']}")

    def _handle_comment(self, robot, robot_config):
        """处理评论"""
        mood = self.service.get_random_mood(exclude_user_id=robot['id'])
        
        if not mood:
            return
        
        result = self.service.comment_mood(robot_config, mood['id'], None)
        
        if result['success']:
            print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {robot['username']} 评论了动态 {mood['id']}")
        else:
            print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {robot['username']} 评论失败: {result['message']}")

    def _handle_follow(self, robot, robot_config):
        """处理关注操作"""
        all_users = self.service.get_all_users()
        
        if not all_users:
            return
        
        target_user = random.choice(all_users)
        
        if target_user['id'] == robot['id']:
            return
        
        result = self.service.follow_user(robot_config, target_user['id'])
        
        if result['success']:
            print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {robot['username']} 关注了 {target_user['username']}")
        else:
            print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {robot['username']} 关注失败: {result['message']}")

    def _handle_friend(self, robot, robot_config):
        """处理好友操作"""
        all_robots = self.service.robot_users_model.get_all_active_robots()
        robot_ids = [r['id'] for r in all_robots]
        
        non_friends = self.service.robot_users_model.get_non_friend_robots(
            robot['id'],
            robot_ids
        )
        
        if not non_friends:
            return
        
        action = random.choice(['send_request', 'accept_request'])
        
        if action == 'send_request':
            target = random.choice(non_friends)
            result = self.service.send_friend_request(robot_config, target['id'])
            
            if result['success']:
                print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {robot['username']} 向 {target['username']} 发送了好友请求")
            else:
                print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {robot['username']} 发送好友请求失败: {result['message']}")
        
        else:
            pending_requests = self.service.get_pending_friend_requests(robot['id'])
            
            if not pending_requests:
                return
            
            request = random.choice(pending_requests)
            result = self.service.accept_friend_request(robot_config, request['id'])
            
            if result['success']:
                print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {robot['username']} 接受了好友请求")
            else:
                print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {robot['username']} 接受好友请求失败: {result['message']}")

    def _check_and_perform_reflection(self):
        """检查并执行自我反思（每天晚上10点）"""
        current_time = datetime.datetime.now()
        current_date = current_time.date()
        current_hour = current_time.hour
        
        if self.last_reflection_date == current_date:
            return
        
        if current_hour >= 22:
            robots = self.service.robot_users_model.get_all_active_robots()
            
            for robot in robots:
                try:
                    robot_config = self.service.robot_users_model.get_robot_config(robot['robot_id'])
                    if not robot_config:
                        continue
                    
                    reflection_prompt = self.service.awareness_service.generate_self_reflection_prompt(
                        robot['robot_id'],
                        'daily'
                    )
                    
                    print(f"[机器人反思] {robot['username']} 开始每日自我反思")
                    
                    self.service.awareness_service.record_self_reflection(
                        robot['robot_id'],
                        f"今日自我反思：{reflection_prompt}",
                        'daily'
                    )
                    
                    print(f"[机器人反思] {robot['username']} 完成每日自我反思")
                    
                except Exception as e:
                    print(f"机器人 {robot['username']} 自我反思时出错: {str(e)}")
            
            self.last_reflection_date = current_date

    def _check_and_perform_learning(self):
        """检查并执行学习适应（每周一次）"""
        current_time = datetime.datetime.now()
        current_date = current_time.date()
        current_weekday = current_time.weekday()
        
        if self.last_learning_date and (current_date - self.last_learning_date).days < 7:
            return
        
        if current_weekday == 0:
            robots = self.service.robot_users_model.get_all_active_robots()
            
            for robot in robots:
                try:
                    robot_config = self.service.robot_users_model.get_robot_config(robot['robot_id'])
                    if not robot_config:
                        continue
                    
                    learning_progress = self.service.learning_service.get_learning_progress(robot['robot_id'])
                    
                    print(f"[机器人学习] {robot['username']} 学习进度: {learning_progress}")
                    
                    learning_plan = self.service.learning_service.generate_learning_plan(robot['robot_id'])
                    
                    print(f"[机器人学习] {robot['username']} 学习计划: {learning_plan}")
                    
                    effectiveness = self.service.learning_service.evaluate_learning_effectiveness(robot['robot_id'])
                    
                    print(f"[机器人学习] {robot['username']} 学习效果: {effectiveness}")
                    
                except Exception as e:
                    print(f"机器人 {robot['username']} 学习时出错: {str(e)}")
            
            self.last_learning_date = current_date


_scheduler = None

def get_scheduler():
    """延迟加载调度器实例"""
    global _scheduler
    if _scheduler is None:
        _scheduler = RobotUsersScheduler()
    return _scheduler
