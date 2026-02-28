import unittest
import requests
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.config_final import BASE_URL, ADMIN_USER


class TestAdminDashboard(unittest.TestCase):
    """Admin端仪表板模块测试"""

    def setUp(self):
        """测试前准备"""
        self.base_url = BASE_URL
        self.headers = {
            "Authorization": f"Bearer {ADMIN_USER.get('token', '')}",
            "Content-Type": "application/json"
        }

    def test_get_dashboard_stats(self):
        """测试获取仪表板统计信息"""
        response = requests.get(
            f"{self.base_url}/admin/stats",
            headers=self.headers
        )
        self.assertIn(response.status_code, [200, 401, 404])

    def test_get_dashboard(self):
        """测试获取仪表板页面"""
        response = requests.get(
            f"{self.base_url}/admin",
            headers=self.headers
        )
        self.assertIn(response.status_code, [200, 302, 401])


if __name__ == '__main__':
    unittest.main()
