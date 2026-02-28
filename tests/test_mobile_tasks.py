import unittest
import requests
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.config_final import BASE_URL, TEST_USER


class TestMobileTasks(unittest.TestCase):
    """Mobile端任务模块测试"""

    def setUp(self):
        """测试前准备"""
        self.base_url = BASE_URL
        
        # 先登录获取token
        login_data = {
            "username": TEST_USER['username'],
            "password": TEST_USER['password']
        }
        response = requests.post(
            f"{self.base_url}/mobile/auth/login",
            json=login_data
        )
        if response.status_code == 200:
            data = response.json()
            if data.get('code') == 0 and 'data' in data and 'token' in data['data']:
                TEST_USER['token'] = data['data']['token']
        
        self.headers = {
            "Authorization": f"Bearer {TEST_USER.get('token', '')}",
            "Content-Type": "application/json"
        }
        self.created_task_ids = []

    def tearDown(self):
        """测试后清理"""
        for task_id in self.created_task_ids:
            try:
                requests.delete(
                    f"{self.base_url}/mobile/tasks/deletetask/{task_id}",
                    headers=self.headers
                )
            except:
                pass

    def test_create_task(self):
        """测试创建任务"""
        task_data = {
            "title": "测试任务",
            "description": "测试任务内容",
            "priority": "high",
            "due_date": "2024-12-31"
        }
        response = requests.post(
            f"{self.base_url}/mobile/tasks/inserttask",
            headers=self.headers,
            json=task_data
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)
        self.assertIn('data', data)
        if 'data' in data and 'task' in data['data']:
            self.created_task_ids.append(data['data']['task']['id'])

    def test_get_tasks(self):
        """测试获取任务列表"""
        response = requests.get(
            f"{self.base_url}/mobile/tasks/listtask",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_get_task_stats(self):
        """测试获取任务统计"""
        response = requests.get(
            f"{self.base_url}/mobile/tasks/listtask/stats",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_update_task(self):
        """测试更新任务"""
        update_data = {
            "title": "更新后的任务",
            "description": "更新后的内容"
        }
        response = requests.put(
            f"{self.base_url}/mobile/tasks/updatetask/1",
            headers=self.headers,
            json=update_data
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_delete_task(self):
        """测试删除任务"""
        response = requests.delete(
            f"{self.base_url}/mobile/tasks/deletetask/1",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)


if __name__ == '__main__':
    unittest.main()