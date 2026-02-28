import unittest
import requests
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.config import BASE_URL, TEST_USER, TEST_TASK


class TestPCTasks(unittest.TestCase):
    """PC端任务模块测试"""

    def setUp(self):
        """测试前准备"""
        self.base_url = BASE_URL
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
                    f"{self.base_url}/tasks/{task_id}",
                    headers=self.headers
                )
            except:
                pass

    def test_get_tasks(self):
        """测试获取任务列表"""
        response = requests.get(
            f"{self.base_url}/tasks",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_create_task(self):
        """测试创建任务"""
        response = requests.post(
            f"{self.base_url}/tasks",
            headers=self.headers,
            json=TEST_TASK
        )
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertIn('id', data)
        self.created_task_ids.append(data['id'])

    def test_update_task(self):
        """测试更新任务"""
        create_response = requests.post(
            f"{self.base_url}/tasks",
            headers=self.headers,
            json=TEST_TASK
        )
        task_id = create_response.json()['id']
        self.created_task_ids.append(task_id)

        updated_data = {
            "title": "更新后的任务",
            "content": "更新后的内容"
        }
        response = requests.put(
            f"{self.base_url}/tasks/{task_id}",
            headers=self.headers,
            json=updated_data
        )
        self.assertEqual(response.status_code, 200)

    def test_delete_task(self):
        """测试删除任务"""
        create_response = requests.post(
            f"{self.base_url}/tasks",
            headers=self.headers,
            json=TEST_TASK
        )
        task_id = create_response.json()['id']

        response = requests.delete(
            f"{self.base_url}/tasks/{task_id}",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_toggle_task_completion(self):
        """测试切换任务完成状态"""
        create_response = requests.post(
            f"{self.base_url}/tasks",
            headers=self.headers,
            json=TEST_TASK
        )
        task_id = create_response.json()['id']
        self.created_task_ids.append(task_id)

        response = requests.put(
            f"{self.base_url}/tasks/{task_id}/toggle",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_get_task_stats(self):
        """测试获取任务统计"""
        response = requests.get(
            f"{self.base_url}/tasks/stats",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)


if __name__ == '__main__':
    unittest.main()
