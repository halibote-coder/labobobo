"""


OneNote模块数据模型


"""





from common.base_model import BaseModel








class NoteModel(BaseModel):


    """笔记数据模型"""





    def __init__(self):


        super().__init__('note')





    def get_by_user(self, user_id, order_by='id DESC', limit=None, offset=None):


        """获取用户的所有笔记"""


        return self.get_all(where='user_id = %s', where_params=(user_id,),


                          order_by=order_by, limit=limit, offset=offset)





    def get_by_id_and_user(self, note_id, user_id):


        """根据ID和用户ID获取笔记"""


        return self.db.select_one('note', where='id = %s AND user_id = %s', where_params=(note_id, user_id))





    def get_by_category(self, user_id, category_id, order_by='id DESC'):


        """获取指定分类的笔记"""


        return self.db.select('note',


                             where='user_id = %s AND category_id = %s',


                             where_params=(user_id, category_id),


                             order_by=order_by)





    def search_notes(self, user_id, keyword):


        """搜索笔记"""


        return self.db.select('note',


                             where='user_id = %s AND (title LIKE %s OR content LIKE %s)',


                             where_params=(user_id, f'%{keyword}%', f'%{keyword}%'),


                             order_by='id DESC')





    def delete_by_id_and_user(self, note_id, user_id):


        """根据ID和用户ID删除笔记"""


        return self.delete('id = %s AND user_id = %s', (note_id, user_id))





    def get_note_stats(self, user_id):


        """获取笔记统计"""


        total = self.count('user_id = %s', (user_id,))


        return {


            'total': total


        }








class NoteCategoryModel(BaseModel):


    """笔记分类数据模型"""





    def __init__(self):


        super().__init__('note_category')





    def get_by_user(self, user_id, order_by='id ASC'):


        """获取用户的所有分类"""


        return self.get_all(where='user_id = %s', where_params=(user_id,), order_by=order_by)





    def get_by_id_and_user(self, category_id, user_id):


        """根据ID和用户ID获取分类"""


        return self.db.select_one('note_category', where='id = %s AND user_id = %s', where_params=(category_id, user_id))





    def get_category_notes_count(self, category_id, user_id):


        """获取分类下的笔记数量"""


        note_model = NoteModel()


        return note_model.count('user_id = %s AND category_id = %s', (user_id, category_id))





    def delete_by_id_and_user(self, category_id, user_id):


        """根据ID和用户ID删除分类及其笔记"""


        note_model = NoteModel()


        


        note_model.delete('category_id = %s AND user_id = %s', (category_id, user_id))


        


        return self.delete('id = %s AND user_id = %s', (category_id, user_id))





    def get_category_stats(self, user_id):


        """获取分类统计"""


        categories = self.get_by_user(user_id)


        


        stats = []


        for category in categories:


            notes_count = self.get_category_notes_count(category['id'], user_id)


            stats.append({


                'id': category['id'],


                'title': category['title'],


                'icon': category['icon'],


                'notes_count': notes_count


            })


        


        return stats


