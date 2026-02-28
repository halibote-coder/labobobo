"""


OneNote模块路由


"""





import datetime


from flask import Blueprint, request, jsonify, render_template


from config.database import BaseMySql


from common.auth.decorators import token_required


from modules.web.onenote.onenote_services import NoteService





bp = Blueprint('onenote', __name__, url_prefix='/onenote', template_folder='templates')


note_service = NoteService()


db = BaseMySql()








@bp.route('/index')


def index():


    """首页"""


    return render_template('onenotelist.html')








@bp.route('/categories', methods=['GET'])


@token_required


def get_categories(current_user):


    """获取分类列表"""


    result = note_service.get_categories(current_user['id'])


    return jsonify(result['data']['categories'])








@bp.route('/list', methods=['GET'])


@token_required


def get_notes(current_user):


    """获取所有笔记"""


    result = note_service.get_user_notes(current_user['id'])


    return jsonify(result['data']['notes'])








@bp.route('/category/<int:category_id>', methods=['GET'])


@token_required


def get_category_notes(current_user, category_id):


    """获取分类下的笔记"""


    result = note_service.get_category_notes(current_user['id'], category_id)


    return jsonify(result['data']['notes'])








@bp.route('/insertcategory', methods=['POST'])


@token_required


def create_category(current_user):


    """创建分类"""


    user_id = current_user['id']


    data = request.get_json()


    


    category_data = {


        'title': data.get('title'),


        'icon': data.get('icon', '📁'),


        'user_id': user_id


    }


    


    result = note_service.create_category(category_data)


    return jsonify(result['data']['category'])








@bp.route('/editcategory/<int:category_id>', methods=['PUT'])


@token_required


def edit_category(current_user, category_id):


    """编辑分类"""


    user_id = current_user['id']


    data = request.get_json()


    


    category_data = {


        'title': data.get('title'),


        'icon': data.get('icon', '📁'),


        'user_id': user_id


    }


    


    result = note_service.update_category(category_id, user_id, category_data)


    return jsonify(result['data']['category'])








@bp.route('/deletecategory/<int:category_id>', methods=['DELETE'])


@token_required


def delete_category(current_user, category_id):


    """删除分类"""


    user_id = current_user['id']


    result = note_service.delete_category(category_id, user_id)


    return jsonify(result)








@bp.route('/insertnote', methods=['POST'])


@token_required


def create_note(current_user):


    """创建笔记"""


    user_id = current_user['id']


    data = request.get_json()


    


    note_data = {


        'title': data.get('title'),


        'content': data.get('content'),


        'user_id': user_id,


        'category_id': data.get('category_id'),


        'created_at': datetime.datetime.now(),


        'updated_at': datetime.datetime.now()


    }


    


    result = note_service.create_note(note_data)


    return jsonify(result['data']['note'])








@bp.route('/insertnote/<int:note_id>', methods=['PUT'])


@token_required


def update_note(current_user, note_id):


    """更新笔记"""


    user_id = current_user['id']


    data = request.get_json()


    


    note_data = {


        'title': data.get('title'),


        'content': data.get('content'),


        'user_id': user_id,


        'updated_at': datetime.datetime.now()


    }


    


    result = note_service.update_note(note_id, user_id, note_data)


    return jsonify(result['data']['note'])








@bp.route('/deletenote/<int:note_id>', methods=['DELETE'])


@token_required


def delete_note(current_user, note_id):


    """删除笔记"""


    user_id = current_user['id']


    result = note_service.delete_note(note_id, user_id)


    return jsonify(result)








@bp.route('/search', methods=['GET'])


@token_required


def search_notes(current_user):


    """搜索笔记"""


    user_id = current_user['id']


    keyword = request.args.get('keyword', '')


    


    result = note_service.search_notes(user_id, keyword)


    return jsonify(result['data']['notes'])








@bp.route('/note/<int:note_id>', methods=['GET'])


@token_required


def get_note(current_user, note_id):


    """获取笔记详情"""


    user_id = current_user['id']


    result = note_service.get_note_by_id(note_id, user_id)


    return jsonify(result['data']['note'])


