from flask import Blueprint, jsonify

bp = Blueprint('mobile_app_version', __name__)

@bp.route('/mobile/api/app_version', methods=['GET'])
def check_app_version():
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {
            'version_code': 2,
            'version_name': '1.1.0',
            'update_content': '1. 修复已知问题\n2. 优化用户体验\n3. 提升应用性能',
            'download_url': 'http://mood.lewes.cn/static/apk/app-release.apk',
            'force_update': False
        }
    })
