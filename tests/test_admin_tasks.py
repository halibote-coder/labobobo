import unittest
import requests
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.config_final import BASE_URL, ADMIN_USER


class TestAdminTasks(unittest.TestCase):
    """Admin端任务管理模块测试"""

    def setUp(self):
        """测试前准备"""
        self.base_url = BASE_URL
        
        # 先登录获取token
        login_data = {
            "username": ADMIN_USER['username'],
            "password": ADMIN_USER['password']
        }
        response = requests.post(
            f"{self.base_url}/admin/auth/login",
            json=login_data
        )
        if response.status_code == 200:
            data = response.json()
            if data.get('code') == 0 and 'data' in data and 'token' in data['data']:
                ADMIN_USER['token'] = data['data']['token']
        
        self.headers = {
            "Authorization": f"Bearer {ADMIN_USER.get('token', '')}",
            "Content-Type": "application/json"
        }

    def test_get_all_tasks(self):
        """测试获取所有任务列表"""
        response = requests.get(
            f"{self.base_url}/admin/tasks/list",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_get_task_by_id(self):
        """测试根据ID获取任务详情"""
        response = requests.get(
            f"{self.base_url}/admin/tasks/1",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_update_task(self):
        """测试更新任务"""
        update_data = {
            "title": "管理员更新的任务",
            "description": "管理员更新的内容",
            "priority": "high"
        }
        response = requests.put(
            f"{self.base_url}/admin/tasks/1",
            headers=self.headers,
            json=update_data
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_delete_task(self):
        """测试删除任务"""
        response = requests.delete(
            f"{self.base_url}/admin/tasks/1",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)


if __name__ == '__main__':
    unittest.main()
