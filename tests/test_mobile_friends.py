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
        self.headers = {
            "Authorization": f"Bearer {TEST_USER.get('token', '')}",
            "Content-Type": "application/json"
        }

    def test_get_friends(self):
        """测试获取好友列表"""
        response = requests.get(
            f"{self.base_url}/mobile/friends",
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
            f"{self.base_url}/mobile/friends/request",
            headers=self.headers,
            json=request_data
        )
        self.assertEqual(response.status_code, 200)

    def test_get_friend_requests(self):
        """测试获取好友请求列表"""
        response = requests.get(
            f"{self.base_url}/mobile/friends/requests",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_accept_friend_request(self):
        """测试接受好友请求"""
        response = requests.put(
            f"{self.base_url}/mobile/friends/request/1/accept",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_reject_friend_request(self):
        """测试拒绝好友请求"""
        response = requests.put(
            f"{self.base_url}/mobile/friends/request/1/reject",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_delete_friend(self):
        """测试删除好友"""
        response = requests.delete(
            f"{self.base_url}/mobile/friends/1",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)


if __name__ == '__main__':
    unittest.main()
