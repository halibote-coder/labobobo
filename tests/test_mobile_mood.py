import unittest
import requests
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.config_final import BASE_URL, TEST_USER


class TestMobileMood(unittest.TestCase):
    """Mobile端动态模块测试"""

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
        self.created_mood_ids = []

    def tearDown(self):
        """测试后清理"""
        for mood_id in self.created_mood_ids:
            try:
                requests.delete(
                    f"{self.base_url}/mobile/mood/deletemood/{mood_id}",
                    headers=self.headers
                )
            except:
                pass

    def test_create_mood(self):
        """测试创建动态"""
        mood_data = {
            "content": "测试动态",
            "location": "测试地点",
            "visibility": "public"
        }
        response = requests.post(
            f"{self.base_url}/mobile/mood/insertmood",
            headers=self.headers,
            json=mood_data
        )
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertIn('id', data)
        self.created_mood_ids.append(data['id'])

    def test_get_moods(self):
        """测试获取动态列表"""
        response = requests.get(
            f"{self.base_url}/mobile/mood/listmood",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_get_mood_by_id(self):
        """测试根据ID获取动态"""
        response = requests.get(
            f"{self.base_url}/mobile/mood/listmood/1",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_update_mood(self):
        """测试更新动态"""
        update_data = {
            "content": "更新后的动态"
        }
        response = requests.put(
            f"{self.base_url}/mobile/mood/updatemood/1",
            headers=self.headers,
            json=update_data
        )
        self.assertEqual(response.status_code, 200)

    def test_delete_mood(self):
        """测试删除动态"""
        response = requests.delete(
            f"{self.base_url}/mobile/mood/deletemood/1",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_like_mood(self):
        """测试点赞动态"""
        response = requests.post(
            f"{self.base_url}/mobile/mood/insertlike/1",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_unlike_mood(self):
        """测试取消点赞动态"""
        response = requests.delete(
            f"{self.base_url}/mobile/mood/deletelike/1",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_add_comment(self):
        """测试添加评论"""
        comment_data = {
            "content": "测试评论"
        }
        response = requests.post(
            f"{self.base_url}/mobile/mood/insertcomment/1",
            headers=self.headers,
            json=comment_data
        )
        self.assertEqual(response.status_code, 200)

    def test_get_comments(self):
        """测试获取评论列表"""
        response = requests.get(
            f"{self.base_url}/mobile/mood/listcomment/1",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)


if __name__ == '__main__':
    unittest.main()