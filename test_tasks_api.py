"""
测试 admin tasks API
"""
import requests
import json

def test_tasks_api():
    """测试任务列表 API"""
    base_url = 'http://127.0.0.1:5000'
    
    print("=== 测试任务列表 API ===")
    
    # 先登录获取 token
    login_url = f'{base_url}/admin/login'
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    
    try:
        response = requests.post(login_url, json=login_data, timeout=5)
        print(f"登录状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if result.get('code') == 0:
                token = result.get('data', {}).get('token')
                print(f"✅ 登录成功!")
                print(f"Token: {token[:50]}...")
                
                # 测试任务列表
                print("\n=== 测试任务列表 ===")
                tasks_url = f'{base_url}/admin/tasks/list?page=1&pageSize=10'
                headers = {'Authorization': f'Bearer {token}'}
                tasks_response = requests.get(tasks_url, headers=headers, timeout=5)
                print(f"任务列表状态码: {tasks_response.status_code}")
                print(f"任务列表响应: {json.dumps(tasks_response.json(), indent=2, ensure_ascii=False)}")
            else:
                print(f"❌ 登录失败: {result.get('message')}")
        else:
            print(f"❌ HTTP 错误: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到服务器，请确保 Flask 应用正在运行")
    except Exception as e:
        print(f"❌ 错误: {e}")

if __name__ == '__main__':
    test_tasks_api()