"""
AI机器人定时任务调度器
"""

import threading
import time
import schedule
from datetime import datetime
from modules.shared.ai_robot.ai_robot_services import AIRobotService


class AIRobotScheduler:
    """AI机器人定时任务调度器"""
    
    def __init__(self, api_key):
        self.api_key = api_key
        self.service = AIRobotService()
        self.is_running = False
        self.thread = None
    
    def run_robot_task(self):
        """执行机器人任务"""
        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        print(f"[{current_time}] 开始执行AI机器人任务...")
        
        try:
            # 生成人生感悟（启用离线模式）
            result = self.service.generate_life_insight(self.api_key, enable_offline=True)
            
            if result['success']:
                # 发布动态
                post_result = self.service.post_mood_as_robot(result['content'])
                
                if post_result['success']:
                    source_info = f"({result['source']})" if 'source' in result else ""
                    print(f"[{current_time}] ✓ AI机器人任务执行成功 {source_info}")
                    print(f"    生成内容: {result['content'][:50]}...")
                    
                    # 如果是离线模式，记录API错误信息
                    if result.get('source') == 'offline_mode' and 'api_error' in result:
                        print(f"    [离线模式] API错误: {result['api_error']}")
                else:
                    print(f"[{current_time}] ✗ 发布动态失败: {post_result['error']}")
            else:
                print(f"[{current_time}] ✗ 生成内容失败: {result['error']}")
                
        except Exception as e:
            print(f"[{current_time}] ✗ 任务执行异常: {e}")
            import traceback
            traceback.print_exc()
    
    def start_scheduler(self):
        """启动定时任务"""
        if self.is_running:
            print("定时任务已经在运行中")
            return
        
        print("启动AI机器人定时任务...")
        
        # 设置每小时执行一次
        schedule.every(1).hours.do(self.run_robot_task)
        
        # 立即执行一次
        self.run_robot_task()
        
        self.is_running = True
        
        # 启动调度线程
        self.thread = threading.Thread(target=self._scheduler_loop)
        self.thread.daemon = True
        self.thread.start()
        
        print("AI机器人定时任务已启动，每小时自动发布动态")
    
    def stop_scheduler(self):
        """停止定时任务"""
        if not self.is_running:
            return
        
        print("停止AI机器人定时任务...")
        self.is_running = False
        schedule.clear()
        print("AI机器人定时任务已停止")
    
    def _scheduler_loop(self):
        """调度器循环"""
        while self.is_running:
            schedule.run_pending()
            time.sleep(60)  # 每分钟检查一次
    
    def run_once(self):
        """立即执行一次任务"""
        return self.run_robot_task()


def start_ai_robot_scheduler(api_key):
    """启动AI机器人调度器（全局函数）"""
    scheduler = AIRobotScheduler(api_key)
    scheduler.start_scheduler()
    return scheduler


def create_ai_robot_user_if_not_exists():
    """如果AI机器人用户不存在，则创建"""
    service = AIRobotService()
    
    # 检查AI机器人用户是否存在
    robot_user = service.get_robot_user()
    
    if not robot_user:
        print("AI机器人用户不存在，正在创建...")
        
        # 创建AI机器人用户
        user_data = {
            'username': 'AI机器人',
            'password': '123456',  # 需要加密
            'email': 'ai_robot@example.com',
            'created_at': datetime.now(),
            'updated_at': datetime.now()
        }
        
        try:
            service.db.insert('users', user_data)
            print("✓ AI机器人用户创建成功")
        except Exception as e:
            print(f"✗ 创建AI机器人用户失败: {e}")
    else:
        print("✓ AI机器人用户已存在")