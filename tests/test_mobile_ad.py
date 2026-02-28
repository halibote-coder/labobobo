import unittest
import requests
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.config import BASE_URL, TEST_USER


class TestMobileAd(unittest.TestCase):
    """手机端广告模块测试"""

    def setUp(self):
        """测试前准备"""
        self.base_url = BASE_URL
        self.headers = {
            "Authorization": f"Bearer {TEST_USER.get('token', '')}",
            "Content-Type": "application/json"
        }

    def test_get_ads(self):
        """测试获取广告列表"""
        response = requests.get(
            f"{self.base_url}/mobilead/list",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_get_ad_detail(self):
        """测试获取广告详情"""
        response = requests.get(
            f"{self.base_url}/mobilead/1",
            headers=self.headers
        )
        self.assertIn(response.status_code, [200, 404])

    def test_track_ad_click(self):
        """测试记录广告点击"""
        response = requests.post(
            f"{self.base_url}/mobilead/1/click",
            headers=self.headers
        )
        self.assertIn(response.status_code, [200, 404])


if __name__ == '__main__':
    unittest.main()
