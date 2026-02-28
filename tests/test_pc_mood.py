import unittest
import requests
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.config import BASE_URL, TEST_USER, TEST_MOOD


class TestPCMood(unittest.TestCase):
    """PC端动态模块测试"""

    def setUp(self):
        """测试前准备"""
        self.base_url = BASE_URL
        self.headers = {
            "Authorization": f"Bearer {TEST_USER.get('token', '')}",
            "Content-Type": "application/json"
        }
        self.created_mood_ids = []

    def tearDown(self):
        """测试后清理"""
        for mood_id in self.created_mood_ids:
            try:
                requests.delete(
                    f"{self.base_url}/mood/{mood_id}",
                    headers=self.headers
                )
            except:
                pass

    def test_get_moods(self):
        """测试获取动态列表"""
        response = requests.get(
            f"{self.base_url}/mood",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_create_mood(self):
        """测试创建动态"""
        response = requests.post(
            f"{self.base_url}/mood",
            headers=self.headers,
            json=TEST_MOOD
        )
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertIn('id', data)
        self.created_mood_ids.append(data['id'])

    def test_update_mood(self):
        """测试更新动态"""
        create_response = requests.post(
            f"{self.base_url}/mood",
            headers=self.headers,
            json=TEST_MOOD
        )
        mood_id = create_response.json()['id']
        self.created_mood_ids.append(mood_id)

        updated_data = {
            "content": "更新后的内容"
        }
        response = requests.put(
            f"{self.base_url}/mood/{mood_id}",
            headers=self.headers,
            json=updated_data
        )
        self.assertEqual(response.status_code, 200)

    def test_delete_mood(self):
        """测试删除动态"""
        create_response = requests.post(
            f"{self.base_url}/mood",
            headers=self.headers,
            json=TEST_MOOD
        )
        mood_id = create_response.json()['id']

        response = requests.delete(
            f"{self.base_url}/mood/{mood_id}",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_like_mood(self):
        """测试点赞动态"""
        create_response = requests.post(
            f"{self.base_url}/mood",
            headers=self.headers,
            json=TEST_MOOD
        )
        mood_id = create_response.json()['id']
        self.created_mood_ids.append(mood_id)

        response = requests.post(
            f"{self.base_url}/mood/{mood_id}/like",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_add_comment(self):
        """测试添加评论"""
        create_response = requests.post(
            f"{self.base_url}/mood",
            headers=self.headers,
            json=TEST_MOOD
        )
        mood_id = create_response.json()['id']
        self.created_mood_ids.append(mood_id)

        comment_data = {
            "content": "测试评论"
        }
        response = requests.post(
            f"{self.base_url}/mood/{mood_id}/comment",
            headers=self.headers,
            json=comment_data
        )
        self.assertEqual(response.status_code, 200)

    def test_get_comments(self):
        """测试获取评论列表"""
        create_response = requests.post(
            f"{self.base_url}/mood",
            headers=self.headers,
            json=TEST_MOOD
        )
        mood_id = create_response.json()['id']
        self.created_mood_ids.append(mood_id)

        response = requests.get(
            f"{self.base_url}/mood/{mood_id}/comments",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)


if __name__ == '__main__':
    unittest.main()
