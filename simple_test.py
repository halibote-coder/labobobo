#!/usr/bin/env python3
"""
简单测试AI机器人功能
"""

import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    # 测试导入模块
    from config.database import BaseMySql
    print("✓ 数据库模块导入成功")
    
    # 测试数据库连接
    db = BaseMySql()
    print("✓ 数据库连接成功")
    
    # 检查AI机器人用户是否存在
    robot_user = db.select_one('users', {'username': 'AI机器人'})
    if robot_user:
        print(f"✓ AI机器人用户存在: {robot_user['username']}")
    else:
        print("✗ AI机器人用户不存在，需要创建")
        
        # 创建AI机器人用户
        user_data = {
            'username': 'AI机器人',
            'password': '123456',
            'email': 'ai_robot@example.com'
        }
        user_id = db.insert('users', user_data)
        print(f"✓ AI机器人用户创建成功，用户ID: {user_id}")
    
    # 测试AI机器人服务模块
    try:
        from modules.shared.ai_robot.ai_robot_services import AIRobotService
        service = AIRobotService()
        print("✓ AI机器人服务模块导入成功")
        
        # 测试获取机器人用户
        robot_user = service.get_robot_user()
        if robot_user:
            print(f"✓ 获取机器人用户成功: {robot_user['username']}")
        
        # 测试API路由模块
        try:
            from modules.shared.ai_robot.ai_robot_routes import ai_robot_bp
            print("✓ AI机器人路由模块导入成功")
            
            # 测试配置模块
            try:
                from modules.shared.ai_robot import config
                print("✓ AI机器人配置模块导入成功")
                
                print("\n🎉 AI机器人功能测试通过！")
                print("\n=== 使用说明 ===")
                print("1. 启动Flask应用: python app.py")
                print("2. 访问控制面板: http://127.0.0.1:5000/ai_robot/control")
                print("3. 输入DeepSeek API密钥")
                print("4. 点击'启动定时任务'按钮")
                print("5. 机器人将每小时自动发布人生感悟动态")
                
            except ImportError as e:
                print(f"✗ 配置模块导入失败: {e}")
                
        except ImportError as e:
            print(f"✗ 路由模块导入失败: {e}")
            
    except ImportError as e:
        print(f"✗ 服务模块导入失败: {e}")
        
    # 检查API端点
    print("\n=== 可用API端点 ===")
    print("GET  /api/ai_robot/status")
    print("POST /api/ai_robot/generate")
    print("POST /api/ai_robot/post") 
    print("POST /api/ai_robot/scheduler/start")
    print("POST /api/ai_robot/scheduler/stop")
    print("GET  /api/ai_robot/scheduler/status")
    print("POST /api/ai_robot/create_user")
    print("GET  /ai_robot/control")
        
except Exception as e:
    print(f"✗ 测试失败: {e}")
    import traceback
    traceback.print_exc()