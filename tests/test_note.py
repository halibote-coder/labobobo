import unittest
from tests.utils import TestUtils
from tests.config import TEST_CATEGORY, TEST_NOTE

class TestNote(unittest.TestCase):
    """Note模块测试"""
    
    def setUp(self):
        """测试前置准备"""
        self.category_id = None
        self.note_id = None
    
    def test_get_categories(self):
        """测试获取分类"""
        response = TestUtils.get("/onenote/categories")
        data = TestUtils.assert_response_success(response)
        self.assertIsInstance(data, list)
    
    def test_create_category(self):
        """测试创建分类"""
        response = TestUtils.post("/onenote/insertcategory", data=TEST_CATEGORY)
        data = TestUtils.assert_response_success(response)
        self.assertEqual(data["title"], TEST_CATEGORY["title"])
        self.assertEqual(data["icon"], TEST_CATEGORY["icon"])
        self.category_id = data["id"]
    
    def test_edit_category(self):
        """测试编辑分类"""
        # 先创建一个分类
        create_response = TestUtils.post("/onenote/insertcategory", data=TEST_CATEGORY)
        create_data = TestUtils.assert_response_success(create_response)
        category_id = create_data["id"]
        
        # 编辑分类
        edit_data = {
            "title": "编辑后的分类",
            "icon": "📂"
        }
        response = TestUtils.put(f"/onenote/editcategory/{category_id}", data=edit_data)
        data = TestUtils.assert_response_success(response)
        self.assertEqual(data["title"], edit_data["title"])
        self.assertEqual(data["icon"], edit_data["icon"])
    
    def test_get_notes(self):
        """测试获取笔记"""
        response = TestUtils.get("/onenote/list")
        data = TestUtils.assert_response_success(response)
        self.assertIsInstance(data, list)
    
    def test_create_note(self):
        """测试创建笔记"""
        # 先创建一个分类
        create_category_response = TestUtils.post("/onenote/insertcategory", data=TEST_CATEGORY)
        create_category_data = TestUtils.assert_response_success(create_category_response)
        category_id = create_category_data["id"]
        
        # 创建笔记
        note_data = {
            "title": TEST_NOTE["title"],
            "content": TEST_NOTE["content"],
            "category_id": category_id
        }
        response = TestUtils.post("/onenote/insertnote", data=note_data)
        data = TestUtils.assert_response_success(response)
        self.assertEqual(data["title"], note_data["title"])
        self.assertEqual(data["content"], note_data["content"])
        self.assertEqual(data["category_id"], note_data["category_id"])
        self.note_id = data["id"]
    
    def test_update_note(self):
        """测试更新笔记"""
        # 先创建一个分类
        create_category_response = TestUtils.post("/onenote/insertcategory", data=TEST_CATEGORY)
        create_category_data = TestUtils.assert_response_success(create_category_response)
        category_id = create_category_data["id"]
        
        # 创建笔记
        note_data = {
            "title": TEST_NOTE["title"],
            "content": TEST_NOTE["content"],
            "category_id": category_id
        }
        create_note_response = TestUtils.post("/onenote/insertnote", data=note_data)
        create_note_data = TestUtils.assert_response_success(create_note_response)
        note_id = create_note_data["id"]
        
        # 更新笔记
        update_data = {
            "title": "更新后的笔记",
            "content": "更新后的笔记内容"
        }
        response = TestUtils.put(f"/onenote/insertnote/{note_id}", data=update_data)
        data = TestUtils.assert_response_success(response)
        self.assertEqual(data["title"], update_data["title"])
        self.assertEqual(data["content"], update_data["content"])
    
    def test_delete_note(self):
        """测试删除笔记"""
        # 先创建一个分类
        create_category_response = TestUtils.post("/onenote/insertcategory", data=TEST_CATEGORY)
        create_category_data = TestUtils.assert_response_success(create_category_response)
        category_id = create_category_data["id"]
        
        # 创建笔记
        note_data = {
            "title": TEST_NOTE["title"],
            "content": TEST_NOTE["content"],
            "category_id": category_id
        }
        create_note_response = TestUtils.post("/onenote/insertnote", data=note_data)
        create_note_data = TestUtils.assert_response_success(create_note_response)
        note_id = create_note_data["id"]
        
        # 删除笔记
        response = TestUtils.delete(f"/onenote/deletenote/{note_id}")
        data = TestUtils.assert_response_success(response)
        self.assertEqual(data["message"], "Note deleted successfully!")
    
    def test_delete_category(self):
        """测试删除分类"""
        # 先创建一个分类
        create_response = TestUtils.post("/onenote/insertcategory", data=TEST_CATEGORY)
        create_data = TestUtils.assert_response_success(create_response)
        category_id = create_data["id"]
        
        # 删除分类
        response = TestUtils.delete(f"/onenote/deletecategory/{category_id}")
        data = TestUtils.assert_response_success(response)
        self.assertEqual(data["message"], "Category deleted successfully!")

if __name__ == '__main__':
    unittest.main()
