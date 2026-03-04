"""
管理员仪表盘模块路由
"""
from flask import Blueprint, render_template, redirect, url_for, jsonify
from config.database import BaseMySql
from modules.admin.admin_dashboard.admin_dashboard_services import AdminDashboardService
from common.auth.admin_decorators import admin_required

bp = Blueprint('admin_dashboard', __name__, url_prefix='/admin', template_folder='templates')
admin_dashboard_service = AdminDashboardService()
db = BaseMySql()


@bp.route('/dashboard')
def dashboard():
    """后台管理仪表盘"""
    return render_template('dashboard.html', title='后台管理')


@bp.route('/api/stats', methods=['GET'])
@admin_required
def get_stats():
    """获取统计数据"""
    try:
        result = admin_dashboard_service.get_stats()
        return jsonify(result)
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取统计数据失败: {str(e)}'
        }), 500


@bp.route('/api/activities', methods=['GET'])
@admin_required
def get_activities():
    """获取活动记录"""
    try:
        result = admin_dashboard_service.get_activities()
        return jsonify(result)
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取活动记录失败: {str(e)}'
        }), 500
