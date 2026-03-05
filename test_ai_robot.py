#!/usr/bin/env python3
"""
测试AI机器人功能
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from modules.shared.ai_robot.ai_robot_services import AIRobotService
from modules.shared.ai_robot.ai_robot_scheduler import create_ai_robot_user_if_not_exists


def test_ai_robot():
    """测试AI机器人功能"""
    print("=== AI机器人功能测试 ===")
    
    # 确保AI机器人用户存在
    create_ai_robot_user_if_not_exists()
    
    service = AIRobotService()
    
    # 测试获取机器人用户
    robot_user = service.get_robot_user()
    if robot_user:
        print(f"✓ AI机器人用户存在: {robot_user['username']}")
    else:
        print("✗ AI机器人用户不存在")
        return
    
    # 测试获取最后发布时间
    last_post_time = service.get_last_robot_post_time()
    if last_post_time:
        print(f"✓ 最后发布时间: {last_post_time}")
    else:
        print("✓ 还没有发布过动态")
    
    # 测试是否应该发布
    should_post = service.should_post_now()
    print(f"✓ 是否应该发布: {should_post}")
    
    # 测试API调用（需要有效的API密钥）
    test_api_key = "your_deepseek_api_key_here"  # 请替换为真实的API密钥
    
    if test_api_key != "your_deepseek_api_key_here":
        print("\n=== 测试DeepSeek API调用 ===")
        
        # 测试生成内容
        result = service.generate_life_insight(test_api_key)
        if result['success']:
            print(f"✓ API调用成功")
            print(f"生成的内容: {result['content'][:100]}...")
            
            # 测试发布动态
            post_result = service.post_mood_as_robot(result['content'])
            if post_result['success']:
                print(f"✓ 动态发布成功，动态ID: {post_result['mood_id']}")
            else:
                print(f"✗ 动态发布失败: {post_result['message']}")
        else:
            print(f"✗ API调用失败: {result.get('error', '未知错误')}")
    else:
        print("\n⚠ 请设置有效的DeepSeek API密钥来测试完整功能")
    
    print("\n=== API端点测试 ===")
    print("以下API端点可用于控制AI机器人:")
    print("1. GET /api/ai_robot/status - 获取机器人状态")
    print("2. POST /api/ai_robot/generate - 生成内容（需要API密钥）")
    print("3. POST /api/ai_robot/post - 发布动态（需要API密钥）")
    print("4. POST /api/ai_robot/scheduler/start - 启动定时任务")
    print("5. POST /api/ai_robot/scheduler/stop - 停止定时任务")
    print("6. GET /api/ai_robot/scheduler/status - 获取定时任务状态")
    print("7. POST /api/ai_robot/create_user - 创建机器人用户")
    
    print("\n=== 使用说明 ===")
    print("1. 确保users表中存在'AI机器人'用户")
    print("2. 设置有效的DeepSeek API密钥")
    print("3. 调用API启动定时任务")
    print("4. 机器人将每小时自动发布人生感悟动态")


if __name__ == '__main__':
    test_ai_robot()