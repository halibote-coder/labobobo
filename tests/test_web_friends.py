import unittest
import requests
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.config_final import BASE_URL, TEST_USER


class TestWebFriends(unittest.TestCase):
    """Web端好友模块测试"""

    def setUp(self):
        """测试前准备"""
        self.base_url = BASE_URL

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

    def test_get_friends(self):
        """测试获取好友列表"""
        response = requests.get(
            f"{self.base_url}/friends/list",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_send_friend_request(self):
        """测试发送好友请求"""
        request_data = {
            "friend_id": 2,
            "message": "你好，我想加你为好友"
        }
        response = requests.post(
            f"{self.base_url}/friends/request",
            headers=self.headers,
            json=request_data
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_get_friend_requests(self):
        """测试获取好友请求列表"""
        response = requests.get(
            f"{self.base_url}/friends/requests",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_accept_friend_request(self):
        """测试接受好友请求"""
        request_data = {
            "action": "accept"
        }
        response = requests.put(
            f"{self.base_url}/friends/request/1",
            headers=self.headers,
            json=request_data
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_reject_friend_request(self):
        """测试拒绝好友请求"""
        request_data = {
            "action": "reject"
        }
        response = requests.put(
            f"{self.base_url}/friends/request/1",
            headers=self.headers,
            json=request_data
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_delete_friend(self):
        """测试删除好友"""
        response = requests.delete(
            f"{self.base_url}/friends/delete/1",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)


if __name__ == '__main__':
    unittest.main()
