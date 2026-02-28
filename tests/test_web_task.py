import unittest
import requests
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.config_final import BASE_URL, TEST_USER


class TestWebTask(unittest.TestCase):
    """Web端任务模块测试"""

    def setUp(self):
        """测试前准备"""
        self.base_url = BASE_URL
        
        # 先登录获取token
        login_data = {
            "username": TEST_USER['username'],
            "password": TEST_USER['password']
        }
        response = requests.post(
            f"{self.base_url}/auth/login",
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
                    f"{self.base_url}/tasks/delete/{task_id}",
                    headers=self.headers
                )
            except:
                pass

    def test_create_task(self):
        """测试创建任务"""
        task_data = {
            "title": "测试任务",
            "content": "测试任务内容",
            "quadrant": "1",
            "due_date": "2024-12-31"
        }
        response = requests.post(
            f"{self.base_url}/tasks/create",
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
            f"{self.base_url}/tasks/list",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_get_task_by_id(self):
        """测试根据ID获取任务"""
        response = requests.get(
            f"{self.base_url}/tasks/list/1",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_update_task(self):
        """测试更新任务"""
        update_data = {
            "title": "更新后的任务",
            "content": "更新后的内容"
        }
        response = requests.put(
            f"{self.base_url}/tasks/onetask/1",
            headers=self.headers,
            json=update_data
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_delete_task(self):
        """测试删除任务"""
        response = requests.delete(
            f"{self.base_url}/tasks/delete/1",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_complete_task(self):
        """测试完成任务"""
        response = requests.post(
            f"{self.base_url}/tasks/complete/1",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_get_task_stats(self):
        """测试获取任务统计"""
        response = requests.get(
            f"{self.base_url}/tasks/stats/data",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_get_today_tasks(self):
        """测试获取今日任务"""
        response = requests.get(
            f"{self.base_url}/tasks/list/today",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_get_week_tasks(self):
        """测试获取7天内任务"""
        response = requests.get(
            f"{self.base_url}/tasks/list/week",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_get_overdue_tasks(self):
        """测试获取已逾期任务"""
        response = requests.get(
            f"{self.base_url}/tasks/list/overdue",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_get_completed_tasks(self):
        """测试获取已完成任务"""
        response = requests.get(
            f"{self.base_url}/tasks/list/completed",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)


if __name__ == '__main__':
    unittest.main()
