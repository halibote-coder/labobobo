import unittest
import requests
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.config_final import BASE_URL, TEST_USER


class TestWebOneNote(unittest.TestCase):
    """Web端笔记模块测试"""

    def setUp(self):
        """测试前准备"""
        self.base_url = BASE_URL
        self.headers = {
            "Authorization": f"Bearer {TEST_USER.get('token', '')}",
            "Content-Type": "application/json"
        }
        self.created_category_ids = []
        self.created_note_ids = []

    def tearDown(self):
        """测试后清理"""
        for note_id in self.created_note_ids:
            try:
                requests.delete(
                    f"{self.base_url}/onenote/notes/{note_id}",
                    headers=self.headers
                )
            except:
                pass
        for category_id in self.created_category_ids:
            try:
                requests.delete(
                    f"{self.base_url}/onenote/categories/{category_id}",
                    headers=self.headers
                )
            except:
                pass

    def test_create_category(self):
        """测试创建分类"""
        category_data = {
            "title": "测试分类",
            "icon": "📁"
        }
        response = requests.post(
            f"{self.base_url}/onenote/categories",
            headers=self.headers,
            json=category_data
        )
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertIn('id', data)
        self.created_category_ids.append(data['id'])

    def test_get_categories(self):
        """测试获取分类列表"""
        response = requests.get(
            f"{self.base_url}/onenote/categories",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_update_category(self):
        """测试更新分类"""
        update_data = {
            "title": "更新后的分类"
        }
        response = requests.put(
            f"{self.base_url}/onenote/categories/1",
            headers=self.headers,
            json=update_data
        )
        self.assertEqual(response.status_code, 200)

    def test_delete_category(self):
        """测试删除分类"""
        response = requests.delete(
            f"{self.base_url}/onenote/categories/1",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_create_note(self):
        """测试创建笔记"""
        note_data = {
            "title": "测试笔记",
            "content": "测试笔记内容",
            "category_id": 1
        }
        response = requests.post(
            f"{self.base_url}/onenote/notes",
            headers=self.headers,
            json=note_data
        )
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertIn('id', data)
        self.created_note_ids.append(data['id'])

    def test_get_notes(self):
        """测试获取笔记列表"""
        response = requests.get(
            f"{self.base_url}/onenote/notes",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_update_note(self):
        """测试更新笔记"""
        update_data = {
            "title": "更新后的笔记",
            "content": "更新后的内容"
        }
        response = requests.put(
            f"{self.base_url}/onenote/notes/1",
            headers=self.headers,
            json=update_data
        )
        self.assertEqual(response.status_code, 200)

    def test_delete_note(self):
        """测试删除笔记"""
        response = requests.delete(
            f"{self.base_url}/onenote/notes/1",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)


if __name__ == '__main__':
    unittest.main()
