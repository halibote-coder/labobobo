"""


管理员仪表盘模块路由


"""





from flask import Blueprint, render_template, redirect, url_for


from config.database import BaseMySql


from modules.admin.admin_dashboard.admin_dashboard_services import AdminDashboardService


from common.auth.admin_decorators import admin_required





bp = Blueprint('admin_dashboard', __name__, url_prefix='/admin')


admin_dashboard_service = AdminDashboardService()


db = BaseMySql()








@bp.route('/')


def index():


    """首页"""


    return redirect(url_for('admin_dashboard.dashboard'))








@bp.route('/dashboard')


def dashboard():


    """后台管理仪表盘"""


    return render_template('dashboard.html', title='后台管理')


