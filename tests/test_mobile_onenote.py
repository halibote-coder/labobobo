import unittest
import requests
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.config import BASE_URL, TEST_USER, TEST_CATEGORY, TEST_NOTE


class TestMobileOneNote(unittest.TestCase):
    """手机端ONENOTE模块测试"""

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
                    f"{self.base_url}/onenote/deletenote/{note_id}",
                    headers=self.headers
                )
            except:
                pass
        for category_id in self.created_category_ids:
            try:
                requests.delete(
                    f"{self.base_url}/onenote/deletecategory/{category_id}",
                    headers=self.headers
                )
            except:
                pass

    def test_get_categories(self):
        """测试获取分类列表"""
        response = requests.get(
            f"{self.base_url}/onenote/categories",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_create_category(self):
        """测试创建分类"""
        response = requests.post(
            f"{self.base_url}/onenote/insertcategory",
            headers=self.headers,
            json=TEST_CATEGORY
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('id', data)
        self.created_category_ids.append(data['id'])

    def test_create_category_with_default_icon(self):
        """测试创建带默认图标的分类"""
        category_data = {
            "title": "测试分类2"
        }
        response = requests.post(
            f"{self.base_url}/onenote/insertcategory",
            headers=self.headers,
            json=category_data
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('id', data)
        self.assertEqual(data['icon'], '📁')
        self.created_category_ids.append(data['id'])

    def test_create_category_missing_title(self):
        """测试缺少标题创建分类"""
        category_data = {
            "icon": "📁"
        }
        response = requests.post(
            f"{self.base_url}/onenote/insertcategory",
            headers=self.headers,
            json=category_data
        )
        self.assertEqual(response.status_code, 200)

    def test_edit_category(self):
        """测试编辑分类"""
        create_response = requests.post(
            f"{self.base_url}/onenote/insertcategory",
            headers=self.headers,
            json=TEST_CATEGORY
        )
        category_id = create_response.json()['id']
        self.created_category_ids.append(category_id)

        updated_data = {
            "title": "更新后的分类",
            "icon": "📂"
        }
        response = requests.put(
            f"{self.base_url}/onenote/editcategory/{category_id}",
            headers=self.headers,
            json=updated_data
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['title'], '更新后的分类')

    def test_edit_nonexistent_category(self):
        """测试编辑不存在的分类"""
        updated_data = {
            "title": "更新后的分类",
            "icon": "📂"
        }
        response = requests.put(
            f"{self.base_url}/onenote/editcategory/99999",
            headers=self.headers,
            json=updated_data
        )
        self.assertEqual(response.status_code, 200)

    def test_delete_category(self):
        """测试删除分类"""
        create_response = requests.post(
            f"{self.base_url}/onenote/insertcategory",
            headers=self.headers,
            json=TEST_CATEGORY
        )
        category_id = create_response.json()['id']

        response = requests.delete(
            f"{self.base_url}/onenote/deletecategory/{category_id}",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_delete_nonexistent_category(self):
        """测试删除不存在的分类"""
        response = requests.delete(
            f"{self.base_url}/onenote/deletecategory/99999",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 404)

    def test_get_notes(self):
        """测试获取笔记列表"""
        response = requests.get(
            f"{self.base_url}/onenote/list",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_create_note(self):
        """测试创建笔记"""
        response = requests.post(
            f"{self.base_url}/onenote/insertnote",
            headers=self.headers,
            json=TEST_NOTE
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('id', data)
        self.created_note_ids.append(data['id'])

    def test_create_note_with_category(self):
        """测试创建带分类的笔记"""
        create_response = requests.post(
            f"{self.base_url}/onenote/insertcategory",
            headers=self.headers,
            json=TEST_CATEGORY
        )
        category_id = create_response.json()['id']
        self.created_category_ids.append(category_id)

        note_data = {
            "title": "测试笔记",
            "content": "测试笔记内容",
            "category_id": category_id
        }
        response = requests.post(
            f"{self.base_url}/onenote/insertnote",
            headers=self.headers,
            json=note_data
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('id', data)
        self.created_note_ids.append(data['id'])

    def test_create_note_missing_title(self):
        """测试缺少标题创建笔记"""
        note_data = {
            "content": "测试笔记内容"
        }
        response = requests.post(
            f"{self.base_url}/onenote/insertnote",
            headers=self.headers,
            json=note_data
        )
        self.assertEqual(response.status_code, 200)

    def test_create_note_missing_content(self):
        """测试缺少内容创建笔记"""
        note_data = {
            "title": "测试笔记"
        }
        response = requests.post(
            f"{self.base_url}/onenote/insertnote",
            headers=self.headers,
            json=note_data
        )
        self.assertEqual(response.status_code, 200)

    def test_update_note(self):
        """测试更新笔记"""
        create_response = requests.post(
            f"{self.base_url}/onenote/insertnote",
            headers=self.headers,
            json=TEST_NOTE
        )
        note_id = create_response.json()['id']
        self.created_note_ids.append(note_id)

        updated_data = {
            "title": "更新后的笔记",
            "content": "更新后的内容"
        }
        response = requests.put(
            f"{self.base_url}/onenote/insertnote/{note_id}",
            headers=self.headers,
            json=updated_data
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['title'], '更新后的笔记')

    def test_update_nonexistent_note(self):
        """测试更新不存在的笔记"""
        updated_data = {
            "title": "更新后的笔记",
            "content": "更新后的内容"
        }
        response = requests.put(
            f"{self.base_url}/onenote/insertnote/99999",
            headers=self.headers,
            json=updated_data
        )
        self.assertEqual(response.status_code, 404)

    def test_delete_note(self):
        """测试删除笔记"""
        create_response = requests.post(
            f"{self.base_url}/onenote/insertnote",
            headers=self.headers,
            json=TEST_NOTE
        )
        note_id = create_response.json()['id']

        response = requests.delete(
            f"{self.base_url}/onenote/deletenote/{note_id}",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_delete_nonexistent_note(self):
        """测试删除不存在的笔记"""
        response = requests.delete(
            f"{self.base_url}/onenote/deletenote/99999",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 404)

    def test_get_category_notes(self):
        """测试获取分类下的笔记"""
        create_response = requests.post(
            f"{self.base_url}/onenote/insertcategory",
            headers=self.headers,
            json=TEST_CATEGORY
        )
        category_id = create_response.json()['id']
        self.created_category_ids.append(category_id)

        response = requests.get(
            f"{self.base_url}/onenote/category/{category_id}",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_get_nonexistent_category_notes(self):
        """测试获取不存在分类下的笔记"""
        response = requests.get(
            f"{self.base_url}/onenote/category/99999",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_create_multiple_notes(self):
        """测试创建多个笔记"""
        for i in range(3):
            note_data = {
                "title": f"测试笔记{i+1}",
                "content": f"测试笔记内容{i+1}"
            }
            response = requests.post(
                f"{self.base_url}/onenote/insertnote",
                headers=self.headers,
                json=note_data
            )
            self.assertEqual(response.status_code, 200)
            data = response.json()
            self.created_note_ids.append(data['id'])


if __name__ == '__main__':
    unittest.main()
