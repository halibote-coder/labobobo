"""


移动端认证模块路由


"""





import datetime


import os


import random


import string


from functools import wraps


import requests


import json





import jwt


from flask import Blueprint, request, jsonify, render_template


from flask_bcrypt import Bcrypt





from config.database import BaseMySql


from config import WECHAT_APPID, WECHAT_APPSECRET, WECHAT_REDIRECT_URI


from common.email.sender import email_sender


from modules.mobile.mobile_auth.mobile_auth_services import MobileAuthService





bp = Blueprint('mobile_auth', __name__, url_prefix='/mobile/auth', template_folder='templates')


bcrypt = Bcrypt()


db = BaseMySql()


mobile_auth_service = MobileAuthService()








def generate_token(length=32):


    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))








def get_token_expiry():


    return datetime.datetime.utcnow() + datetime.timedelta(hours=24)








def token_required(f):


    @wraps(f)


    def decorated(*args, **kwargs):


        token = None


        if 'Authorization' in request.headers:


            auth_header = request.headers['Authorization']


            if auth_header.startswith('Bearer '):


                token = auth_header.split(" ")[1]





        if not token:


            return jsonify({'code': 401, 'message': 'Token is missing!'}), 401





        current_user = mobile_auth_service.verify_token(token)


        if not current_user:


            return jsonify({'code': 401, 'message': 'Token is invalid!'}), 401





        return f(current_user, *args, **kwargs)





    return decorated








@bp.route('/auth')


def signup():


    return render_template('mobile_auth.html')








@bp.route('/login', methods=['POST'])


def login():


    data = request.get_json()





    if not data or not data.get('username') or not data.get('password'):


        return jsonify({'code': 400, 'message': 'Missing credentials!'}), 400


    


    username = data['username']


    password = data['password']


    


    result = mobile_auth_service.login(username, password)


    


    if result['code'] != 0:


        return jsonify(result), 401


    


    try:


        from modules.web.achievements.achievements_services import AchievementsService; achievements_service = AchievementsService(); record_login_achievement = achievements_service.record_login_achievement


        record_login_achievement(result['data']['user']['id'])


    except Exception as e:


        print(f"记录登录成就失败: {str(e)}")


    


    return jsonify(result), 200








@bp.route('/register', methods=['POST'])


def register():


    data = request.get_json()





    if not data or not data.get('username') or not data.get('email') or not data.get('password'):


        return jsonify({'code': 400, 'message': 'Missing required fields!'}), 400





    username = data['username']


    email = data['email']


    password = data['password']


    


    result = mobile_auth_service.register(username, email, password)


    


    if result['code'] != 0:


        return jsonify(result), 400


    


    user_id = result['data']['user_id']


    


    try:


        verification_token = generate_token()


        email_sender.send_verification_email(email, verification_token)


        print(f"邮箱验证邮件已发送至: {email}")


    except Exception as e:


        print(f"发送验证邮件失败: {str(e)}")





    return jsonify(result), 201








@bp.route('/wechat/login', methods=['POST'])


def wechat_login():


    if not WECHAT_APPID:


        return jsonify({'code': 500, 'message': '微信APPID未配置'}), 500





    data = request.get_json()


    code = data.get('code')





    if not code:


        return jsonify({'code': 400, 'message': '获取code失败'}), 400





    result = mobile_auth_service.wechat_login(code)


    


    if result['code'] != 0:


        return jsonify(result), 400


    


    try:


        from modules.web.achievements.achievements_services import AchievementsService; achievements_service = AchievementsService(); record_login_achievement = achievements_service.record_login_achievement


        record_login_achievement(result['data']['user']['id'])


    except Exception as e:


        print(f"记录登录成就失败: {str(e)}")


    


    return jsonify(result), 200


