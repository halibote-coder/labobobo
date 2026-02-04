import datetime

from flask import Blueprint, request, jsonify, render_template,json

from core.config import BaseMySql
from frontend.auth import token_required

app = Blueprint('onenote', __name__, url_prefix='/onenote')
db = BaseMySql()

@app.route('/index')
def index():
    """首页"""
    return render_template('onenotelist.html')

# 获取分类
@app.route('/categories', methods=['GET'])
@token_required
def get_categories(current_user):
    categories = db.select('note_category', where='user_id = %s', where_params=(current_user['id'],),
                           order_by='id ASC')
    return jsonify([category for category in categories])

# 获取笔记
@app.route('/list', methods=['GET'])
@token_required
def get_note(current_user):
    onenote = db.select('note', where='user_id = %s', where_params=(current_user['id'],),
                      order_by=' id DESC')

    return jsonify([task for task in onenote])

# 获取分类下的笔记
@app.route('/category/<int:category_id>', methods=['GET'])
@token_required
def get_category_notes(current_user, category_id):
    categories = db.select('note', where='user_id = %s AND category_id = %s', where_params=(current_user['id'], category_id),
                           order_by='id DESC')
    return jsonify([category for category in categories])

# 创建分类
@app.route('/insertcategory', methods=['POST'])
@token_required
def create_category(current_user):
    user_id = current_user['id']
    data = request.get_json()
    new_category = {
        'title': data.get('title'),
        'icon': data.get('icon', '📁'),
        'user_id': user_id
    }
    category_id =  db.insert('note_category', new_category)
    new_category['id'] = category_id  # 添加 ID 到返回的数据中
    return jsonify(new_category)

# 编辑分类
@app.route('/editcategory/<int:category_id>', methods=['PUT'])
@token_required
def edit_category(current_user, category_id):
    user_id = current_user['id']
    data = request.get_json()
    new_category = {
        'title': data.get('title'),
        'icon': data.get('icon', '📁'),
        'user_id': user_id
    }
    db.update('note_category', new_category, where='id = %s AND user_id = %s', where_params=(category_id, user_id))
    category = db.query_one('SELECT * FROM note_category WHERE id = %s AND user_id = %s', (category_id, user_id))
    return jsonify(category)
# 删除分类
@app.route('/deletecategory/<int:category_id>', methods=['DELETE'])
@token_required
def delete_category(current_user, category_id):
    user_id = current_user['id']
    category = db.query_one('SELECT * FROM note_category WHERE id = %s AND user_id = %s', (category_id, user_id))
    if not category:
        return jsonify({'error': 'Category not found'}), 404

    # 删除分类
    db.delete_one('note_category', where='id = %s AND user_id = %s', where_params=(category_id, user_id))
    #  删除分类下笔记
    db.delete('note', where='category_id = %s AND user_id = %s', where_params=(category_id, user_id))
    return jsonify({'message': 'Category deleted successfully!'})


#创建笔记
@app.route('/insertnote', methods=['POST'])
@token_required
def create_note(current_user):
    user_id = current_user['id']
    data = request.get_json()
    new_note = {
        'title': data.get('title'),
        'content': data.get('content'),
        'user_id': user_id,
        'category_id': data.get('category_id'),
        'created_at': datetime.datetime.now(),
        'updated_at': datetime.datetime.now()
    }
    note_id =  db.insert('note', new_note)
    new_note['id'] = note_id  # 添加 ID 到返回的数据中
    return jsonify(new_note)

# 更新笔记内容
@app.route('/insertnote/<int:note_id>', methods=['PUT'])
# 更新单个任务的完成状态
@token_required
def update_note(current_user, note_id):
    user_id = current_user['id']
    notes = db.query_one('SELECT * FROM note WHERE id = %s AND user_id = %s', (note_id, user_id))
    if not notes:
        return jsonify({'message': 'Task not found!'}), 404
    data = request.get_json()

    # 准备要插入的数据字典
    note_data = {
        'title': data.get('title'),
        'content': data.get('content'),
        'user_id': user_id  # user_id 现在是整数 ID
    }

    db.update('note', note_data, where='id = %s AND user_id = %s', where_params=(note_id, user_id))

    # 查询更新后的完整笔记数据
    updated_note = db.query_one('SELECT * FROM note WHERE id = %s AND user_id = %s', (note_id, user_id))

    return jsonify(updated_note)



@app.route('/deletenote/<int:note_id>', methods=['DELETE'])
@token_required
def delete_task(current_user, note_id):
    user_id = current_user['id']
    note = db.query_one('SELECT * FROM note WHERE id = %s AND user_id = %s', (note_id, user_id))
    if not note:
        return jsonify({'message': 'Note not found!'}), 404

    db.delete_one('note', where='id = %s AND user_id = %s', where_params=(note_id, user_id))
    return jsonify({'message': 'Note deleted successfully!'})

