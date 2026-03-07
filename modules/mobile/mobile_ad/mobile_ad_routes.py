"""
移动端广告模块路由
"""
from flask import Blueprint, request, render_template, redirect, url_for, jsonify
import jwt
from config import JWT_SECRET
from modules.mobile.mobile_auth.mobile_auth_services import MobileAuthService

bp = Blueprint('mobile_ad', __name__, url_prefix='/mobile/ad', template_folder='templates')
mobile_auth_service = MobileAuthService()


@bp.route('/splash', methods=['GET'])
def splash():
    """开屏广告页面"""
    redirect_url = request.args.get('redirect', '/mobile/mood/index')
    
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    if not token:
        token = request.args.get('token', '')
    if not token:
        token = request.cookies.get('token', '')
    
    if token:
        try:
            data = jwt.decode(token, JWT_SECRET, algorithms=['HS256'])
            current_user = mobile_auth_service.get_user(data['user_id'])
            if current_user:
                return redirect(redirect_url)
        except:
            pass
    
    return render_template('mobile_splash.html', redirect_url=redirect_url)
