"""


认证模块路由


"""





import datetime


import os


import requests


from functools import wraps





import jwt


from flask import Blueprint, request, jsonify, render_template, redirect





from config.database import BaseMySql


from config import WECHAT_APPID, WECHAT_APPSECRET, WECHAT_REDIRECT_URI


from modules.web.auth.auth_services import AuthService


from common.email.sender import email_sender





bp = Blueprint('auth', __name__, url_prefix='/auth', template_folder='templates')


auth_service = AuthService()


db = BaseMySql()








def token_required(f):


    """Token认证装饰器"""


    @wraps(f)


    def decorated(*args, **kwargs):


        token = None


        if 'Authorization' in request.headers:


            auth_header = request.headers['Authorization']


            if auth_header.startswith('Bearer '):


                token = auth_header.split(" ")[1]





        if not token:


            return jsonify({'code': 401, 'message': 'Token is missing!'}), 401





        current_user = auth_service.verify_token(token)


        if not current_user:


            return jsonify({'code': 401, 'message': 'Token is invalid!'}), 401





        return f(current_user, *args, **kwargs)





    return decorated








@bp.route('/signup')


def signup():


    """注册页面"""


    return render_template('signup.html')








@bp.route('/register', methods=['POST'])


def register():


    """用户注册"""


    data = request.get_json()





    if not data or not data.get('username') or not data.get('email') or not data.get('password'):


        return jsonify({'message': 'Missing required fields!'}), 400





    result = auth_service.register(data)





    if result['code'] != 0:


        return jsonify(result), 400





    user_id = result['data']['user']['id']


    verification_token = result['data']['verification_token']





    try:


        email_sender.send_verification_email(data['email'], verification_token)


        print(f"邮箱验证邮件已发送至: {data['email']}")


    except Exception as e:


        print(f"发送验证邮件失败: {str(e)}")





    return jsonify({'message': 'User created successfully! 请检查邮箱进行验证。'}), 201








@bp.route('/login', methods=['POST'])


def login():


    """用户登录"""


    data = request.get_json()





    if not data or not data.get('username') or not data.get('password'):


        return jsonify({'message': 'Missing credentials!'}), 400





    result = auth_service.login(data['username'], data['password'])





    if result['code'] != 0:


        return jsonify(result), 401





    user_id = result['data']['user']['id']





    try:


        from modules.web.achievements.achievements_services import AchievementsService; achievements_service = AchievementsService(); record_login_achievement = achievements_service.record_login_achievement


        record_login_achievement(user_id)


    except Exception as e:


        print(f"记录登录成就失败: {str(e)}")





    return jsonify(result), 200








@bp.route('/wechat/login')


def wechat_login():


    """微信登录 - 生成二维码"""


    if not WECHAT_APPID:


        return jsonify({'message': '微信APPID未配置'}), 500





    import urllib.parse


    encoded_redirect_uri = urllib.parse.quote(WECHAT_REDIRECT_URI, safe='')


    auth_url = f"https://open.weixin.qq.com/connect/qrconnect?appid={WECHAT_APPID}&redirect_uri={encoded_redirect_uri}&response_type=code&scope=snsapi_login&state=STATE#wechat_redirect"





    return jsonify({'auth_url': auth_url}), 200








@bp.route('/wechat/callback')


def wechat_callback():


    """微信回调处理"""


    code = request.args.get('code')


    state = request.args.get('state')





    if not code:


        return jsonify({'message': '获取code失败'}), 400





    print(f"微信回调参数: code={code}, state={state}")


    print(f"使用的APPID: {WECHAT_APPID}")


    print(f"使用的APPSECRET: {WECHAT_APPSECRET}")





    token_url = f"https://api.weixin.qq.com/sns/oauth2/access_token?appid={WECHAT_APPID}&secret={WECHAT_APPSECRET}&code={code}&grant_type=authorization_code"


    print(f"获取access_token的URL: {token_url}")





    try:


        response = requests.get(token_url, timeout=10)


        print(f"获取access_token的响应: {response.text}")


        data = response.json()





        if 'errcode' in data:


            error_msg = f'获取access_token失败: {data.get("errmsg")}，错误码: {data.get("errcode")}'


            print(error_msg)


            return jsonify({'message': error_msg}), 400





        access_token = data.get('access_token')


        openid = data.get('openid')


        print(f"获取到的access_token: {access_token}")


        print(f"获取到的openid: {openid}")





        userinfo_url = f"https://api.weixin.qq.com/sns/userinfo?access_token={access_token}&openid={openid}&lang=zh_CN"


        print(f"获取用户信息的URL: {userinfo_url}")


        userinfo_response = requests.get(userinfo_url, timeout=10)


        print(f"获取用户信息的响应: {userinfo_response.text}")


        userinfo = userinfo_response.json()





        if 'errcode' in userinfo:


            error_msg = f'获取用户信息失败: {userinfo.get("errmsg")}，错误码: {userinfo.get("errcode")}'


            print(error_msg)


            return jsonify({'message': error_msg}), 400





        nickname = userinfo.get('nickname', '')





        result = auth_service.wechat_login(openid, nickname)





        if result['code'] != 0:


            return jsonify(result), 400





        token = result['data']['token']


        user_id = result['data']['user']['id']





        try:


            from modules.web.achievements.achievements_services import AchievementsService; achievements_service = AchievementsService(); record_login_achievement = achievements_service.record_login_achievement


            record_login_achievement(user_id)


        except Exception as e:


            print(f"记录登录成就失败: {str(e)}")





        return redirect(f"/?token={token}&user_id={user_id}")





    except Exception as e:


        return jsonify({'message': f'微信登录失败: {str(e)}'}), 500








@bp.route('/wechat/qrcode')


def wechat_qrcode():


    """显示微信登录二维码"""


    return render_template('wechat_qrcode.html')








@bp.route('/verify_email')


def verify_email():


    """验证邮箱"""


    token = request.args.get('token')





    if not token:


        return render_template('message.html', message='验证链接无效！', type='error')





    result = auth_service.verify_email(token)





    if result['code'] != 0:


        return render_template('message.html', message='验证链接已过期或无效！', type='error')





    return render_template('message.html', message='邮箱验证成功！您现在可以登录了。', type='success')








@bp.route('/forgot_password')


def forgot_password():


    """忘记密码页面"""


    return render_template('forgot_password.html')








@bp.route('/request_reset', methods=['POST'])


def request_reset():


    """请求密码重置"""


    data = request.get_json()





    if not data or not data.get('email'):


        return jsonify({'message': '请输入邮箱地址！'}), 400





    result = auth_service.request_password_reset(data['email'])





    if result['code'] != 0:


        return jsonify(result), 404





    reset_token = result['data']['reset_token']





    try:


        email_sender.send_reset_password_email(data['email'], reset_token)


        print(f"密码重置邮件已发送至: {data['email']}")


        return jsonify({'message': '密码重置邮件已发送，请检查邮箱！'}), 200


    except Exception as e:


        print(f"发送密码重置邮件失败: {str(e)}")


        return jsonify({'message': '发送邮件失败，请稍后重试！'}), 500








@bp.route('/reset_password')


def reset_password():


    """重置密码页面"""


    token = request.args.get('token')





    if not token:


        return render_template('message.html', message='重置链接无效！', type='error')





    user = db.select_one('users', where='reset_token = %s AND token_expires_at > %s', where_params=(token, datetime.datetime.utcnow()))





    if not user:


        return render_template('message.html', message='重置链接已过期或无效！', type='error')





    return render_template('reset_password.html', token=token)








@bp.route('/update_password', methods=['POST'])


def update_password():


    """更新密码"""


    data = request.get_json()





    if not data or not data.get('token') or not data.get('password'):


        return jsonify({'message': '缺少必要参数！'}), 400





    result = auth_service.reset_password(data['token'], data['password'])





    if result['code'] != 0:


        return jsonify(result), 400





    return jsonify({'message': '密码重置成功！您现在可以登录了。'}), 200








@bp.route('/logout', methods=['POST'])


@token_required


def logout(current_user):


    """用户登出"""


    return jsonify({


        'code': 0,


        'message': '登出成功'


    })








@bp.route('/refresh', methods=['POST'])


def refresh_token():


    """刷新Token"""


    data = request.get_json()


    refresh_token = data.get('refresh_token')





    if not refresh_token:


        return jsonify({'code': 400, 'message': '缺少refresh_token'}), 400





    result = auth_service.refresh_token(refresh_token)





    if result['code'] != 0:


        return jsonify(result), 401





    return jsonify(result), 200


