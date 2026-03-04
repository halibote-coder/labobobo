"""
微信用户模块路由
"""

from flask import Blueprint, request, jsonify, current_app
from flask_cors import CORS
import jwt
import requests
import datetime
import hashlib
import base64
import json
from Crypto.Cipher import AES
import logging
from functools import wraps
import os
from dotenv import load_dotenv

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

bp = Blueprint('weuser', __name__, url_prefix='/weuser')
user_sessions = {}
user_info_store = {}


class WeChatUtils:
    @staticmethod
    def decrypt_data(encrypted_data, iv, session_key):
        """解密微信加密数据"""
        try:
            session_key = base64.b64decode(session_key)
            encrypted_data = base64.b64decode(encrypted_data)
            iv = base64.b64decode(iv)

            cipher = AES.new(session_key, AES.MODE_CBC, iv)
            decrypted = cipher.decrypt(encrypted_data)

            pad = decrypted[-1]
            if pad < 1 or pad > 32:
                pad = 0
            decrypted = decrypted[:-pad]

            result = json.loads(decrypted.decode('utf-8'))

            if 'watermark' in result and result['watermark']['appid'] == current_app.config['WECHAT_APPID']:
                return result
            else:
                return None
        except Exception as e:
            logger.error(f"解密数据失败: {str(e)}")
            return None


@bp.route('/login', methods=['POST'])
def wechat_login():
    """微信登录"""
    try:
        data = request.get_json()
        code = data.get('code')
        
        if not code:
            return jsonify({'code': 400, 'message': 'code不能为空'}), 400
        
        appid = current_app.config.get('WECHAT_APPID')
        secret = current_app.config.get('WECHAT_SECRET')
        
        url = f"https://api.weixin.qq.com/sns/jscode2session?appid={appid}&secret={secret}&js_code={code}&grant_type=authorization_code"
        
        response = requests.get(url)
        result = response.json()
        
        if 'errcode' in result:
            return jsonify({'code': 400, 'message': result.get('errmsg', '登录失败')}), 400
        
        openid = result.get('openid')
        session_key = result.get('session_key')
        
        user_sessions[openid] = {
            'openid': openid,
            'session_key': session_key,
            'login_time': datetime.datetime.now()
        }
        
        return jsonify({
            'code': 0,
            'message': '登录成功',
            'data': {
                'openid': openid
            }
        })
    except Exception as e:
        logger.error(f"微信登录异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'登录失败: {str(e)}'}), 500


@bp.route('/decrypt', methods=['POST'])
def decrypt_user_info():
    """解密用户信息"""
    try:
        data = request.get_json()
        encrypted_data = data.get('encryptedData')
        iv = data.get('iv')
        session_key = data.get('sessionKey')
        
        if not all([encrypted_data, iv, session_key]):
            return jsonify({'code': 400, 'message': '参数不完整'}), 400
        
        decrypted_data = WeChatUtils.decrypt_data(encrypted_data, iv, session_key)
        
        if not decrypted_data:
            return jsonify({'code': 400, 'message': '解密失败'}), 400
        
        return jsonify({
            'code': 0,
            'message': '解密成功',
            'data': decrypted_data
        })
    except Exception as e:
        logger.error(f"解密用户信息异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'解密失败: {str(e)}'}), 500
