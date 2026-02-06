import datetime
from flask import Blueprint, request, jsonify, render_template
from core.config import BaseMySql
from utils.admin_decorators import admin_required

app = Blueprint('admin_moods', __name__, url_prefix='/admin/moods')
db = BaseMySql()


@app.route('/')
@admin_required
def index():
    """心情管理页面"""
    return render_template('admin/moods.html')


@app.route('/list', methods=['GET'])
@admin_required
def get_moods():
    """获取所有心情列表"""
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('pageSize', 10, type=int)
        offset = (page - 1) * page_size
        
        search = request.args.get('search', '')
        visibility = request.args.get('visibility', '')
        
        where_conditions = []
        where_params = []
        
        if search:
            where_conditions.append('(content LIKE %s OR tags LIKE %s)')
            where_params.extend([f'%{search}%', f'%{search}%'])
        
        if visibility:
            where_conditions.append('visibility = %s')
            where_params.append(visibility)
        
        where_clause = ' AND '.join(where_conditions) if where_conditions else '1=1'
        
        count_query = f'SELECT COUNT(*) as total FROM mood WHERE {where_clause}'
        total_result = db.query_one(count_query, tuple(where_params) if where_params else ())
        total = total_result['total'] if total_result else 0
        
        query = f'''
            SELECT m.*, u.username, u.email
            FROM mood m
            LEFT JOIN users u ON m.user_id = u.id
            WHERE {where_clause}
            ORDER BY m.created_at DESC
            LIMIT %s OFFSET %s
        '''
        where_params.extend([page_size, offset])
        moods = db.query(query, tuple(where_params))
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'moods': moods,
                'total': total,
                'page': page,
                'pageSize': page_size
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取心情列表失败: {str(e)}'
        }), 500


@app.route('/<int:mood_id>', methods=['GET'])
@admin_required
def get_mood(mood_id):
    """获取单个心情详情"""
    try:
        query = '''
            SELECT m.*, u.username, u.email
            FROM mood m
            LEFT JOIN users u ON m.user_id = u.id
            WHERE m.id = %s
        '''
        mood = db.query_one(query, (mood_id,))
        
        if not mood:
            return jsonify({
                'code': 404,
                'message': '心情不存在'
            }), 404
        
        # 增加浏览次数
        db.execute('UPDATE mood SET views = views + 1 WHERE id = %s', (mood_id,))
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'mood': mood
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取心情详情失败: {str(e)}'
        }), 500


@app.route('/', methods=['POST'])
@admin_required
def create_mood():
    """创建心情"""
    try:
        data = request.get_json()
        
        content = data.get('content', '')
        mood_type = data.get('mood_type', 'happy')
        tags = data.get('tags', '')
        visibility = data.get('visibility', 'public')
        user_id = data.get('user_id')
        
        if not content:
            return jsonify({
                'code': 400,
                'message': '心情内容不能为空'
            }), 400
        
        if not user_id:
            return jsonify({
                'code': 400,
                'message': '用户ID不能为空'
            }), 400
        
        query = '''
            INSERT INTO mood (user_id, content, mood_type, tags, visibility, created_at, updated_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        '''
        params = (
            user_id, content, mood_type, tags, visibility,
            datetime.datetime.now(), datetime.datetime.now()
        )
        
        mood_id = db.execute(query, params)
        
        return jsonify({
            'code': 0,
            'message': '心情创建成功',
            'data': {
                'mood_id': mood_id
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'创建心情失败: {str(e)}'
        }), 500


@app.route('/<int:mood_id>', methods=['PUT'])
@admin_required
def update_mood(mood_id):
    """更新心情"""
    try:
        data = request.get_json()
        
        content = data.get('content')
        mood_type = data.get('mood_type')
        tags = data.get('tags')
        visibility = data.get('visibility')
        user_id = data.get('user_id')
        
        update_fields = []
        update_params = []
        
        if content is not None:
            update_fields.append('content = %s')
            update_params.append(content)
        
        if mood_type is not None:
            update_fields.append('mood_type = %s')
            update_params.append(mood_type)
        
        if tags is not None:
            update_fields.append('tags = %s')
            update_params.append(tags)
        
        if visibility is not None:
            update_fields.append('visibility = %s')
            update_params.append(visibility)
        
        if user_id is not None:
            update_fields.append('user_id = %s')
            update_params.append(user_id)
        
        if not update_fields:
            return jsonify({
                'code': 400,
                'message': '没有要更新的字段'
            }), 400
        
        update_fields.append('updated_at = %s')
        update_params.append(datetime.datetime.now())
        update_params.append(mood_id)
        
        query = f'UPDATE mood SET {", ".join(update_fields)} WHERE id = %s'
        db.execute(query, tuple(update_params))
        
        return jsonify({
            'code': 0,
            'message': '心情更新成功'
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'更新心情失败: {str(e)}'
        }), 500


@app.route('/<int:mood_id>', methods=['DELETE'])
@admin_required
def delete_mood(mood_id):
    """删除心情"""
    try:
        query = 'DELETE FROM mood WHERE id = %s'
        db.execute(query, (mood_id,))
        
        return jsonify({
            'code': 0,
            'message': '心情删除成功'
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'删除心情失败: {str(e)}'
        }), 500
