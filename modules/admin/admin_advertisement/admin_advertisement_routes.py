"""


广告管理模块路由


"""





import datetime


from flask import Blueprint, request, jsonify, render_template


from config.database import BaseMySql


from common.auth.admin_decorators import admin_required


from modules.admin.admin_advertisement.admin_advertisement_services import AdvertisementService





bp = Blueprint('admin_advertisement', __name__, url_prefix='/admin/advertisement')


advertisement_service = AdvertisementService()


db = BaseMySql()








@bp.route('/')
def index():
    """广告管理页面"""
    return jsonify({'code': 0, 'message': 'Advertisement management API'})








@bp.route('/list', methods=['GET'])


@admin_required


def get_advertisements():


    """获取广告列表"""


    try:


        page = request.args.get('page', 1, type=int)


        page_size = request.args.get('pageSize', 10, type=int)


        


        search = request.args.get('search', '')


        ad_type = request.args.get('ad_type', '')


        status = request.args.get('status', '')


        


        result = advertisement_service.get_advertisements(search, ad_type, status, page, page_size)


        return jsonify(result)


    except Exception as e:


        return jsonify({


            'code': 500,


            'message': f'获取广告列表失败: {str(e)}'


        }), 500








@bp.route('/<int:ad_id>', methods=['GET'])


@admin_required


def get_advertisement(ad_id):


    """获取单个广告详情"""


    try:


        result = advertisement_service.get_advertisement(ad_id)


        return jsonify(result)


    except Exception as e:


        return jsonify({


            'code': 500,


            'message': f'获取广告详情失败: {str(e)}'


        }), 500








@bp.route('/', methods=['POST'])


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


        


        result = advertisement_service.create_advertisement(title, image_url, link_url, ad_type, position_code, status, start_time, end_time, priority)


        return jsonify(result)


    except Exception as e:


        return jsonify({


            'code': 500,


            'message': f'创建广告失败: {str(e)}'


        }), 500








@bp.route('/<int:ad_id>', methods=['PUT'])


@admin_required


def update_advertisement(ad_id):


    """更新广告"""


    try:


        data = request.get_json()


        


        update_data = {}


        


        if data.get('title') is not None:


            update_data['title'] = data.get('title')


        


        if data.get('image_url') is not None:


            update_data['image_url'] = data.get('image_url')


        


        if data.get('link_url') is not None:


            update_data['link_url'] = data.get('link_url')


        


        if data.get('ad_type') is not None:


            update_data['ad_type'] = data.get('ad_type')


        


        if data.get('position_code') is not None:


            update_data['position_code'] = data.get('position_code')


        


        if data.get('status') is not None:


            update_data['status'] = data.get('status')


        


        if data.get('start_time') is not None:


            update_data['start_time'] = data.get('start_time')


        


        if data.get('end_time') is not None:


            update_data['end_time'] = data.get('end_time')


        


        if data.get('priority') is not None:


            update_data['priority'] = data.get('priority')


        


        update_data['updated_at'] = datetime.datetime.now()


        


        result = advertisement_service.update_advertisement(ad_id, update_data)


        return jsonify(result)


    except Exception as e:


        return jsonify({


            'code': 500,


            'message': f'更新广告失败: {str(e)}'


        }), 500








@bp.route('/<int:ad_id>', methods=['DELETE'])


@admin_required


def delete_advertisement(ad_id):


    """删除广告"""


    try:


        result = advertisement_service.delete_advertisement(ad_id)


        return jsonify(result)


    except Exception as e:


        return jsonify({


            'code': 500,


            'message': f'删除广告失败: {str(e)}'


        }), 500








@bp.route('/positions', methods=['GET'])


@admin_required


def get_positions():


    """获取所有广告位"""


    try:


        result = advertisement_service.get_positions()


        return jsonify(result)


    except Exception as e:


        return jsonify({


            'code': 500,


            'message': f'获取广告位失败: {str(e)}'


        }), 500








@bp.route('/statistics', methods=['GET'])


@admin_required


def get_statistics():


    """获取广告统计"""


    try:


        ad_id = request.args.get('ad_id', type=int)


        


        result = advertisement_service.get_statistics(ad_id)


        return jsonify(result)


    except Exception as e:


        return jsonify({


            'code': 500,


            'message': f'获取统计信息失败: {str(e)}'


        }), 500








@bp.route('/batch_update_status', methods=['POST'])


@admin_required


def batch_update_status():


    """批量更新广告状态"""


    try:


        data = request.get_json()


        ad_ids = data.get('ad_ids', [])


        status = data.get('status', 'active')


        


        result = advertisement_service.batch_update_status(ad_ids, status)


        return jsonify(result)


    except Exception as e:


        return jsonify({


            'code': 500,


            'message': f'批量更新状态失败: {str(e)}'


        }), 500


