import unittest
import requests
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.config_final import BASE_URL, TEST_USER, TEST_USER_2


class TestMobileFriends(unittest.TestCase):
    """Mobile端好友模块测试"""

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

    def test_get_friends(self):
        """测试获取好友列表"""
        response = requests.get(
            f"{self.base_url}/mobile/friends/listfriend",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_send_friend_request(self):
        """测试发送好友请求"""
        request_data = {
            "friend_id": TEST_USER_2.get('id', 1),
            "message": "测试添加好友"
        }
        response = requests.post(
            f"{self.base_url}/mobile/friends/insertfriendrequest",
            headers=self.headers,
            json=request_data
        )
        self.assertEqual(response.status_code, 200)

    def test_get_friend_requests(self):
        """测试获取好友请求列表"""
        response = requests.get(
            f"{self.base_url}/mobile/friends/listfriendrequest",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_accept_friend_request(self):
        """测试接受好友请求"""
        response = requests.put(
            f"{self.base_url}/mobile/friends/updatefriendrequest/1",
            headers=self.headers,
            json={"action": "accept"}
        )
        self.assertEqual(response.status_code, 200)

    def test_reject_friend_request(self):
        """测试拒绝好友请求"""
        response = requests.put(
            f"{self.base_url}/mobile/friends/updatefriendrequest/1",
            headers=self.headers,
            json={"action": "reject"}
        )
        self.assertEqual(response.status_code, 200)

    def test_delete_friend(self):
        """测试删除好友"""
        response = requests.delete(
            f"{self.base_url}/mobile/friends/deletefriend/1",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)


if __name__ == '__main__':
    unittest.main()