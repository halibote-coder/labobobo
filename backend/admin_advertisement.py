import datetime
from flask import Blueprint, request, jsonify, render_template
from core.config import BaseMySql
from utils.admin_decorators import admin_required

app = Blueprint('admin_advertisement', __name__, url_prefix='/admin/advertisement')
db = BaseMySql()


@app.route('/')
def index():
    """广告管理页面"""
    return render_template('admin/advertisements.html')


@app.route('/list', methods=['GET'])
@admin_required
def get_advertisements():
    """获取广告列表"""
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('pageSize', 10, type=int)
        offset = (page - 1) * page_size
        
        search = request.args.get('search', '')
        ad_type = request.args.get('ad_type', '')
        status = request.args.get('status', '')
        
        where_conditions = []
        where_params = []
        
        if search:
            where_conditions.append('(title LIKE %s OR position_code LIKE %s)')
            where_params.extend([f'%{search}%', f'%{search}%'])
        
        if ad_type:
            where_conditions.append('ad_type = %s')
            where_params.append(ad_type)
        
        if status:
            where_conditions.append('status = %s')
            where_params.append(status)
        
        where_clause = ' AND '.join(where_conditions) if where_conditions else '1=1'
        
        count_query = f'SELECT COUNT(*) as total FROM advertisement WHERE {where_clause}'
        total_result = db.query_one(count_query, tuple(where_params) if where_params else ())
        total = total_result['total'] if total_result else 0
        
        query = f'''
            SELECT a.*, p.name as position_name
            FROM advertisement a
            LEFT JOIN ad_position p ON a.position_code = p.code
            WHERE {where_clause}
            ORDER BY a.priority DESC, a.created_at DESC
            LIMIT %s OFFSET %s
        '''
        where_params.extend([page_size, offset])
        advertisements = db.query(query, tuple(where_params))
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'advertisements': advertisements,
                'total': total,
                'page': page,
                'pageSize': page_size,
                'has_more': page * page_size < total
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取广告列表失败: {str(e)}'
        }), 500


@app.route('/<int:ad_id>', methods=['GET'])
@admin_required
def get_advertisement(ad_id):
    """获取单个广告详情"""
    try:
        query = '''
            SELECT a.*, p.name as position_name
            FROM advertisement a
            LEFT JOIN ad_position p ON a.position_code = p.code
            WHERE a.id = %s
        '''
        advertisement = db.query_one(query, (ad_id,))
        
        if not advertisement:
            return jsonify({
                'code': 404,
                'message': '广告不存在'
            }), 404
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'advertisement': advertisement
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取广告详情失败: {str(e)}'
        }), 500


@app.route('/', methods=['POST'])
@admin_required
def create_advertisement():
    """创建广告"""
    try:
        data = request.get_json()
        
        title = data.get('title', '')
        image_url = data.get('image_url', '')
        link_url = data.get('link_url', '')
        ad_type = data.get('ad_type', 'banner')
        position_code = data.get('position_code', '')
        status = data.get('status', 'active')
        start_time = data.get('start_time')
        end_time = data.get('end_time')
        priority = data.get('priority', 0)
        
        if not title:
            return jsonify({
                'code': 400,
                'message': '广告标题不能为空'
            }), 400
        
        if not image_url:
            return jsonify({
                'code': 400,
                'message': '广告图片不能为空'
            }), 400
        
        query = '''
            INSERT INTO advertisement (title, image_url, link_url, ad_type, position_code, status, start_time, end_time, priority, created_at, updated_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        '''
        params = (
            title, image_url, link_url, ad_type, position_code, status,
            start_time, end_time, priority,
            datetime.datetime.now(), datetime.datetime.now()
        )
        
        ad_id = db.execute(query, params)
        
        return jsonify({
            'code': 0,
            'message': '广告创建成功',
            'data': {
                'ad_id': ad_id
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'创建广告失败: {str(e)}'
        }), 500


@app.route('/<int:ad_id>', methods=['PUT'])
@admin_required
def update_advertisement(ad_id):
    """更新广告"""
    try:
        data = request.get_json()
        
        title = data.get('title')
        image_url = data.get('image_url')
        link_url = data.get('link_url')
        ad_type = data.get('ad_type')
        position_code = data.get('position_code')
        status = data.get('status')
        start_time = data.get('start_time')
        end_time = data.get('end_time')
        priority = data.get('priority')
        
        update_fields = []
        update_params = []
        
        if title is not None:
            update_fields.append('title = %s')
            update_params.append(title)
        
        if image_url is not None:
            update_fields.append('image_url = %s')
            update_params.append(image_url)
        
        if link_url is not None:
            update_fields.append('link_url = %s')
            update_params.append(link_url)
        
        if ad_type is not None:
            update_fields.append('ad_type = %s')
            update_params.append(ad_type)
        
        if position_code is not None:
            update_fields.append('position_code = %s')
            update_params.append(position_code)
        
        if status is not None:
            update_fields.append('status = %s')
            update_params.append(status)
        
        if start_time is not None:
            update_fields.append('start_time = %s')
            update_params.append(start_time)
        
        if end_time is not None:
            update_fields.append('end_time = %s')
            update_params.append(end_time)
        
        if priority is not None:
            update_fields.append('priority = %s')
            update_params.append(priority)
        
        if not update_fields:
            return jsonify({
                'code': 400,
                'message': '没有要更新的字段'
            }), 400
        
        update_fields.append('updated_at = %s')
        update_params.append(datetime.datetime.now())
        update_params.append(ad_id)
        
        query = f'UPDATE advertisement SET {", ".join(update_fields)} WHERE id = %s'
        db.execute(query, tuple(update_params))
        
        return jsonify({
            'code': 0,
            'message': '广告更新成功'
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'更新广告失败: {str(e)}'
        }), 500


@app.route('/<int:ad_id>', methods=['DELETE'])
@admin_required
def delete_advertisement(ad_id):
    """删除广告"""
    try:
        query = 'DELETE FROM advertisement WHERE id = %s'
        db.execute(query, (ad_id,))
        
        return jsonify({
            'code': 0,
            'message': '广告删除成功'
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'删除广告失败: {str(e)}'
        }), 500


@app.route('/positions', methods=['GET'])
@admin_required
def get_positions():
    """获取所有广告位"""
    try:
        query = '''
            SELECT *
            FROM ad_position
            WHERE status = 'active'
            ORDER BY platform, id
        '''
        positions = db.query(query)
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'positions': positions
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取广告位失败: {str(e)}'
        }), 500


@app.route('/statistics', methods=['GET'])
@admin_required
def get_statistics():
    """获取广告统计"""
    try:
        ad_id = request.args.get('ad_id', type=int)
        
        where_clause = '1=1'
        where_params = []
        
        if ad_id:
            where_clause = 'ad_id = %s'
            where_params.append(ad_id)
        
        total_query = f'SELECT COUNT(*) as total FROM ad_statistics WHERE {where_clause}'
        total_result = db.query_one(total_query, tuple(where_params) if where_params else ())
        total = total_result['total'] if total_result else 0
        
        view_query = f'SELECT COUNT(*) as views FROM ad_statistics WHERE action = "view" AND {where_clause}'
        view_result = db.query_one(view_query, tuple(where_params) if where_params else ())
        views = view_result['views'] if view_result else 0
        
        click_query = f'SELECT COUNT(*) as clicks FROM ad_statistics WHERE action = "click" AND {where_clause}'
        click_result = db.query_one(click_query, tuple(where_params) if where_params else ())
        clicks = click_result['clicks'] if click_result else 0
        
        ctr = (clicks / views * 100) if views > 0 else 0
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'total': total,
                'views': views,
                'clicks': clicks,
                'ctr': round(ctr, 2)
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取统计信息失败: {str(e)}'
        }), 500


@app.route('/batch_update_status', methods=['POST'])
@admin_required
def batch_update_status():
    """批量更新广告状态"""
    try:
        data = request.get_json()
        ad_ids = data.get('ad_ids', [])
        status = data.get('status', 'active')
        
        if not ad_ids:
            return jsonify({
                'code': 400,
                'message': '请选择要更新的广告'
            }), 400
        
        placeholders = ', '.join(['%s'] * len(ad_ids))
        query = f'UPDATE advertisement SET status = %s, updated_at = %s WHERE id IN ({placeholders})'
        params = [status, datetime.datetime.now()] + ad_ids
        db.execute(query, tuple(params))
        
        return jsonify({
            'code': 0,
            'message': f'成功更新 {len(ad_ids)} 个广告的状态'
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'批量更新状态失败: {str(e)}'
        }), 500
