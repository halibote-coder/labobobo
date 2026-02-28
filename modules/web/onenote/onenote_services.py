"""


OneNote模块服务层


"""





import datetime


from common.base_service import BaseService


from modules.web.onenote.onenote_models import NoteModel, NoteCategoryModel








class NoteService(BaseService):


    """笔记业务逻辑服务"""





    def __init__(self):


        self.note_model = NoteModel()


        self.category_model = NoteCategoryModel()





    def get_user_notes(self, user_id, limit=None, offset=None):


        """获取用户的所有笔记"""


        notes = self.note_model.get_by_user(user_id, limit=limit, offset=offset)


        return self.format_response(data={'notes': notes})





    def get_note_by_id(self, note_id, user_id):


        """根据ID获取笔记"""


        note = self.note_model.get_by_id_and_user(note_id, user_id)


        if not note:


            return self.format_error(404, 'Note not found')


        return self.format_response(data={'note': note})





    def create_note(self, note_data):


        """创建笔记"""


        required_fields = ['title', 'content']


        is_valid, error_msg = self.validate_required_fields(note_data, required_fields)


        if not is_valid:


            return self.format_error(400, error_msg)





        note_data['created_at'] = datetime.datetime.now()


        note_data['updated_at'] = datetime.datetime.now()


        


        note_id = self.note_model.create(note_data)


        note_data['id'] = note_id





        return self.format_response(data={'note': note_data})





    def update_note(self, note_id, user_id, note_data):


        """更新笔记"""


        note = self.note_model.get_by_id_and_user(note_id, user_id)


        if not note:


            return self.format_error(404, 'Note not found')





        note_data['updated_at'] = datetime.datetime.now()


        


        self.note_model.update(note_data, 'id = %s AND user_id = %s', (note_id, user_id))


        


        updated_note = self.note_model.get_by_id_and_user(note_id, user_id)


        return self.format_response(data={'note': updated_note})





    def delete_note(self, note_id, user_id):


        """删除笔记"""


        note = self.note_model.get_by_id_and_user(note_id, user_id)


        if not note:


            return self.format_error(404, 'Note not found')





        self.note_model.delete_by_id_and_user(note_id, user_id)


        return self.format_response(message='Note deleted successfully')





    def search_notes(self, user_id, keyword):


        """搜索笔记"""


        if not keyword:


            return self.format_response(data={'notes': []})


        


        notes = self.note_model.search_notes(user_id, keyword)


        return self.format_response(data={'notes': notes})





    def get_categories(self, user_id):


        """获取所有分类"""


        categories = self.category_model.get_by_user(user_id)


        


        category_stats = self.category_model.get_category_stats(user_id)


        


        result = []


        for category in categories:


            stat = next((s for s in category_stats if s['id'] == category['id']), None)


            if stat:


                category['notes_count'] = stat['notes_count']


            else:


                category['notes_count'] = 0


            result.append(category)


        


        return self.format_response(data={'categories': result})





    def get_category_by_id(self, category_id, user_id):


        """根据ID获取分类"""


        category = self.category_model.get_by_id_and_user(category_id, user_id)


        if not category:


            return self.format_error(404, 'Category not found')


        


        notes_count = self.category_model.get_category_notes_count(category_id, user_id)


        category['notes_count'] = notes_count


        


        return self.format_response(data={'category': category})





    def create_category(self, category_data):


        """创建分类"""


        required_fields = ['title']


        is_valid, error_msg = self.validate_required_fields(category_data, required_fields)


        if not is_valid:


            return self.format_error(400, error_msg)





        if 'icon' not in category_data:


            category_data['icon'] = '📁'


        


        category_id = self.category_model.create(category_data)


        category_data['id'] = category_id


        category_data['notes_count'] = 0





        return self.format_response(data={'category': category_data})





    def update_category(self, category_id, user_id, category_data):


        """更新分类"""


        category = self.category_model.get_by_id_and_user(category_id, user_id)


        if not category:


            return self.format_error(404, 'Category not found')





        if 'icon' not in category_data:


            category_data['icon'] = category.get('icon', '📁')


        


        self.category_model.update(category_data, 'id = %s AND user_id = %s', (category_id, user_id))


        


        updated_category = self.category_model.get_by_id_and_user(category_id, user_id)


        notes_count = self.category_model.get_category_notes_count(category_id, user_id)


        updated_category['notes_count'] = notes_count


        


        return self.format_response(data={'category': updated_category})





    def delete_category(self, category_id, user_id):


        """删除分类及其笔记"""


        category = self.category_model.get_by_id_and_user(category_id, user_id)


        if not category:


            return self.format_error(404, 'Category not found')





        self.category_model.delete_by_id_and_user(category_id, user_id)


        return self.format_response(message='Category deleted successfully')





    def get_category_notes(self, user_id, category_id):


        """获取分类下的笔记"""


        category = self.category_model.get_by_id_and_user(category_id, user_id)


        if not category:


            return self.format_error(404, 'Category not found')





        notes = self.note_model.get_by_category(user_id, category_id)


        return self.format_response(data={'notes': notes})





    def get_note_stats(self, user_id):


        """获取笔记统计"""


        note_stats = self.note_model.get_note_stats(user_id)


        categories = self.category_model.get_by_user(user_id)


        


        stats = {


            'total_notes': note_stats['total'],


            'total_categories': len(categories)


        }


        


        return self.format_response(data={'stats': stats})


