"""
管理员心情管理模块路由
"""
import datetime
from flask import Blueprint, request, jsonify, render_template
from config.database import BaseMySql
from common.auth.admin_decorators import admin_required

bp = Blueprint('admin_moods', __name__, url_prefix='/admin/moods', template_folder='templates')
db = BaseMySql()


@bp.route('/')
def index():
    """心情管理页面"""
    return render_template('moods.html')


@bp.route('/list', methods=['GET'])
@admin_required
def get_moods():
    """获取所有动态列表"""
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
            search_pattern = f'%{search}%'
            where_params.extend([search_pattern, search_pattern])

        if visibility:
            where_conditions.append('visibility = %s')
            where_params.append(visibility)

        where_clause = ' AND '.join(where_conditions) if where_conditions else '1=1'

        total = db.count('mood', where=where_clause, where_params=tuple(where_params) if where_params else None)

        moods = db.select_join(
            table='mood m',
            joins=[{'table': 'users u', 'on': 'm.user_id = u.id', 'type': 'LEFT'}],
            fields='m.*, u.username, u.email',
            where=where_clause,
            where_params=tuple(where_params) if where_params else None,
            order_by='m.created_at DESC',
            limit=page_size,
            offset=offset
        )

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


@bp.route('/', methods=['POST'])
@admin_required
def create_mood():
    """创建心情"""
    try:
        data = request.get_json()

        content = data.get('content', '')
        user_id = data.get('user_id')
        mood_type = data.get('mood_type', 'happy')
        visibility = data.get('visibility', 'public')
        tags = data.get('tags', '')

        if not content:
            return jsonify({
                'code': 400,
                'message': '内容不能为空'
            }), 400

        if not user_id:
            return jsonify({
                'code': 400,
                'message': '用户ID不能为空'
            }), 400

        mood_data = {
            'content': content,
            'user_id': user_id,
            'mood_type': mood_type,
            'visibility': visibility,
            'tags': tags,
            'created_at': datetime.datetime.now()
        }

        mood_id = db.insert('mood', mood_data)

        return jsonify({
            'code': 0,
            'message': '创建成功',
            'data': {'mood_id': mood_id}
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'创建心情失败: {str(e)}'
        }), 500


@bp.route('/<int:mood_id>', methods=['GET'])
@admin_required
def get_mood(mood_id):
    """获取单个心情详情"""
    try:
        mood = db.select_join_one(
            table='mood m',
            joins=[{'table': 'users u', 'on': 'm.user_id = u.id', 'type': 'LEFT'}],
            fields='m.*, u.username, u.email',
            where='m.id = %s',
            where_params=(mood_id,)
        )

        if not mood:
            return jsonify({
                'code': 404,
                'message': '心情不存在'
            }), 404

        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {'mood': mood}
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取心情详情失败: {str(e)}'
        }), 500


@bp.route('/<int:mood_id>', methods=['PUT'])
@admin_required
def update_mood(mood_id):
    """更新心情"""
    try:
        data = request.get_json()

        update_data = {}
        for field in ['content', 'mood_type', 'visibility', 'tags']:
            if field in data:
                update_data[field] = data[field]

        if update_data:
            update_data['updated_at'] = datetime.datetime.now()
            db.update('mood', update_data, where='id = %s', where_params=(mood_id,))

        return jsonify({
            'code': 0,
            'message': '更新成功'
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'更新心情失败: {str(e)}'
        }), 500


@bp.route('/<int:mood_id>', methods=['DELETE'])
@admin_required
def delete_mood(mood_id):
    """删除心情"""
    try:
        db.delete_one('mood', where='id = %s', where_params=(mood_id,))
        return jsonify({
            'code': 0,
            'message': '删除成功'
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'删除心情失败: {str(e)}'
        }), 500