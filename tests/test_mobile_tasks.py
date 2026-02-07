import unittest
import requests
import json
import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from tests.config import BASE_URL, TEST_USER

class TestMobileTasks(unittest.TestCase):
    """手机端任务模块测试"""
    
    def setUp(self):
        """测试前置准备"""
        self.base_url = BASE_URL
        self.token = TEST_USER.get("token", "test-token")
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
        self.task_id = None
    
    def test_get_tasks_list(self):
        """测试获取任务列表"""
        url = f"{self.base_url}/mobiletasks/list"
        params = {
            "page": 1,
            "pageSize": 20
        }
        
        response = requests.get(url, headers=self.headers, params=params)
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertIn("code", data)
        self.assertEqual(data["code"], 0)
        self.assertIn("data", data)
        self.assertIn("tasks", data["data"])
        self.assertIn("has_more", data["data"])
        self.assertIn("total", data["data"])
        
        print(f"✅ 获取任务列表成功，共 {data['data'].get('total', 0)} 个任务")
    
    def test_get_tasks_with_pagination(self):
        """测试分页获取任务列表"""
        url = f"{self.base_url}/mobiletasks/list"
        
        # 获取第一页
        params1 = {"page": 1, "pageSize": 10}
        response1 = requests.get(url, headers=self.headers, params=params1)
        data1 = response1.json()
        
        self.assertEqual(data1["code"], 0)
        self.assertIn("tasks", data1["data"])
        self.assertIn("has_more", data1["data"])
        
        print(f"✅ 第一页获取成功，共 {len(data1['data']['tasks'])} 个任务")
        
        # 如果有更多数据，获取第二页
        if data1["data"]["has_more"]:
            params2 = {"page": 2, "pageSize": 10}
            response2 = requests.get(url, headers=self.headers, params=params2)
            data2 = response2.json()
            
            self.assertEqual(data2["code"], 0)
            self.assertIn("tasks", data2["data"])
            
            print(f"✅ 第二页获取成功，共 {len(data2['data']['tasks'])} 个任务")
    
    def test_create_task(self):
        """测试创建任务"""
        url = f"{self.base_url}/mobiletasks/list"
        
        task_data = {
            "title": "手机端测试任务",
            "content": "这是一个手机端测试任务的内容",
            "quadrant": "1",
            "due_date": "2024-12-31",
            "completed": False
        }
        
        response = requests.post(url, headers=self.headers, json=task_data)
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertEqual(data["code"], 0)
        self.assertIn("data", data)
        
        # 验证返回的任务数据
        task = data["data"]
        self.assertEqual(task["title"], task_data["title"])
        self.assertEqual(task["content"], task_data["content"])
        self.assertEqual(task["quadrant"], task_data["quadrant"])
        self.assertEqual(task["due_date"], task_data["due_date"])
        self.assertEqual(task["completed"], task_data["completed"])
        self.assertIn("id", task)
        
        self.task_id = task["id"]
        print(f"✅ 创建任务成功，任务ID: {self.task_id}")
    
    def test_create_task_with_validation(self):
        """测试创建任务的验证"""
        url = f"{self.base_url}/mobiletasks/list"
        
        # 测试缺少必填字段
        invalid_data = {
            "content": "测试内容"
            # 缺少 title 和 quadrant
        }
        
        response = requests.post(url, headers=self.headers, json=invalid_data)
        # 期望返回错误状态码或错误信息
        self.assertIn(response.status_code, [400, 422])
        
        print("✅ 任务验证测试通过，缺少必填字段时返回错误")
    
    def test_update_task(self):
        """测试更新任务"""
        # 先创建一个任务
        create_url = f"{self.base_url}/mobiletasks/list"
        create_data = {
            "title": "待更新的任务",
            "content": "原始内容",
            "quadrant": "2",
            "due_date": "2024-12-31",
            "completed": False
        }
        
        create_response = requests.post(create_url, headers=self.headers, json=create_data)
        create_result = create_response.json()
        
        if create_result["code"] != 0:
            self.skipTest("无法创建测试任务，跳过更新测试")
        
        task_id = create_result["data"]["id"]
        
        # 更新任务
        update_url = f"{self.base_url}/mobiletasks/list/{task_id}"
        update_data = {
            "title": "更新后的任务",
            "content": "更新后的内容",
            "quadrant": "1",
            "due_date": "2025-01-15",
            "completed": True
        }
        
        response = requests.put(update_url, headers=self.headers, json=update_data)
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertEqual(data["code"], 0)
        self.assertIn("data", data)
        
        # 验证更新后的数据
        task = data["data"]
        self.assertEqual(task["title"], update_data["title"])
        self.assertEqual(task["content"], update_data["content"])
        self.assertEqual(task["quadrant"], update_data["quadrant"])
        self.assertEqual(task["due_date"], update_data["due_date"])
        self.assertEqual(task["completed"], update_data["completed"])
        
        print(f"✅ 更新任务成功，任务ID: {task_id}")
    
    def test_toggle_task_completion(self):
        """测试切换任务完成状态"""
        # 先创建一个未完成的任务
        create_url = f"{self.base_url}/mobiletasks/list"
        create_data = {
            "title": "测试完成状态",
            "content": "测试内容",
            "quadrant": "1",
            "completed": False
        }
        
        create_response = requests.post(create_url, headers=self.headers, json=create_data)
        create_result = create_response.json()
        
        if create_result["code"] != 0:
            self.skipTest("无法创建测试任务，跳过完成状态测试")
        
        task_id = create_result["data"]["id"]
        
        # 切换为完成状态
        toggle_url = f"{self.base_url}/mobiletasks/onetask/{task_id}"
        toggle_data = {"completed": True}
        
        response = requests.put(toggle_url, headers=self.headers, json=toggle_data)
        self.assertEqual(response.status_code, 200)
        
        # 验证状态已更新
        data = response.json()
        self.assertEqual(data["code"], 0)
        
        print(f"✅ 切换任务完成状态成功，任务ID: {task_id}")
    
    def test_delete_task(self):
        """测试删除任务"""
        # 先创建一个任务
        create_url = f"{self.base_url}/mobiletasks/list"
        create_data = {
            "title": "待删除的任务",
            "content": "这个任务将被删除",
            "quadrant": "4",
            "completed": False
        }
        
        create_response = requests.post(create_url, headers=self.headers, json=create_data)
        create_result = create_response.json()
        
        if create_result["code"] != 0:
            self.skipTest("无法创建测试任务，跳过删除测试")
        
        task_id = create_result["data"]["id"]
        
        # 删除任务
        delete_url = f"{self.base_url}/mobiletasks/list/delete/{task_id}"
        response = requests.delete(delete_url, headers=self.headers)
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertEqual(data["code"], 0)
        
        print(f"✅ 删除任务成功，任务ID: {task_id}")
    
    def test_get_task_stats(self):
        """测试获取任务统计"""
        url = f"{self.base_url}/mobiletasks/list/stats"
        
        response = requests.get(url, headers=self.headers)
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertEqual(data["code"], 0)
        self.assertIn("data", data)
        
        # 验证统计数据
        stats = data["data"]
        self.assertIn("total_tasks", stats)
        self.assertIn("completed_tasks", stats)
        self.assertIn("overdue_tasks", stats)
        self.assertIn("completion_rate", stats)
        
        print(f"✅ 获取任务统计成功")
        print(f"   总任务: {stats['total_tasks']}")
        print(f"   已完成: {stats['completed_tasks']}")
        print(f"   已逾期: {stats['overdue_tasks']}")
        print(f"   完成率: {stats['completion_rate']}%")
    
    def test_search_tasks(self):
        """测试搜索任务"""
        # 先创建一个包含特定关键词的任务
        create_url = f"{self.base_url}/mobiletasks/list"
        create_data = {
            "title": "搜索测试任务_关键词",
            "content": "这是一个用于搜索测试的任务",
            "quadrant": "1",
            "completed": False
        }
        
        create_response = requests.post(create_url, headers=self.headers, json=create_data)
        create_result = create_response.json()
        
        if create_result["code"] != 0:
            self.skipTest("无法创建测试任务，跳过搜索测试")
        
        # 获取任务列表（搜索功能在前端实现，这里只测试API返回）
        url = f"{self.base_url}/mobiletasks/list"
        response = requests.get(url, headers=self.headers, params={"page": 1, "pageSize": 20})
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["code"], 0)
        
        print(f"✅ 搜索功能测试通过，获取到 {len(data['data']['tasks'])} 个任务")
    
    def test_task_quadrants(self):
        """测试任务象限分类"""
        quadrants = ["1", "2", "3", "4"]
        quadrant_names = {
            "1": "重要且紧急",
            "2": "重要不紧急",
            "3": "紧急不重要",
            "4": "不紧急不重要"
        }
        
        for quadrant in quadrants:
            create_url = f"{self.base_url}/mobiletasks/list"
            create_data = {
                "title": f"测试象限{quadrant}",
                "content": f"测试{quadrant_names[quadrant]}的任务",
                "quadrant": quadrant,
                "completed": False
            }
            
            response = requests.post(create_url, headers=self.headers, json=create_data)
            self.assertEqual(response.status_code, 200)
            
            data = response.json()
            self.assertEqual(data["code"], 0)
            self.assertEqual(data["data"]["quadrant"], quadrant)
            
            print(f"✅ 象限{quadrant}({quadrant_names[quadrant]})测试通过")

if __name__ == '__main__':
    unittest.main()
