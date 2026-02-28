import unittest
import requests
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.config_final import BASE_URL, TEST_USER, TEST_USER_2


class TestMobileUser(unittest.TestCase):
    """Mobile端用户模块测试"""

    def setUp(self):
        """测试前准备"""
        self.base_url = BASE_URL
        self.headers = {
            "Authorization": f"Bearer {TEST_USER.get('token', '')}",
            "Content-Type": "application/json"
        }

    def test_get_profile(self):
        """测试获取用户资料"""
        response = requests.get(
            f"{self.base_url}/mobile/user/profile",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_update_profile(self):
        """测试更新用户资料"""
        update_data = {
            "nickname": "测试昵称",
            "bio": "测试简介"
        }
        response = requests.put(
            f"{self.base_url}/mobile/user/profile",
            headers=self.headers,
            json=update_data
        )
        self.assertEqual(response.status_code, 200)

    def test_follow_user(self):
        """测试关注用户"""
        user_id = TEST_USER_2.get('id', 1)
        response = requests.post(
            f"{self.base_url}/mobile/user/follow/{user_id}",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_unfollow_user(self):
        """测试取消关注"""
        user_id = TEST_USER_2.get('id', 1)
        response = requests.delete(
            f"{self.base_url}/mobile/user/unfollow/{user_id}",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_get_followers(self):
        """测试获取粉丝列表"""
        response = requests.get(
            f"{self.base_url}/mobile/user/followers",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_get_following(self):
        """测试获取关注列表"""
        response = requests.get(
            f"{self.base_url}/mobile/user/following",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_search_users(self):
        """测试搜索用户"""
        response = requests.get(
            f"{self.base_url}/mobile/user/search?q=test",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)


if __name__ == '__main__':
    unittest.main()
