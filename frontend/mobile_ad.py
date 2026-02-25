import datetime
from flask import Blueprint, request, jsonify, render_template
from core.config import BaseMySql

app = Blueprint('mobile_ad', __name__, url_prefix='/mobile/ad')
db = BaseMySql()


@app.route('/placement', methods=['GET'])
def ad_placement():
    """广告位页面"""
    position_code = request.args.get('position_code', 'home_banner')
    ad_type = request.args.get('ad_type', 'banner')
    return render_template('mobile_ad_placement.html', position_code=position_code, ad_type=ad_type)


@app.route('/splash', methods=['GET'])
def splash_ad():
    """开屏广告页面"""
    return render_template('mobile_splash_ad.html')


@app.route('/get', methods=['GET'])
def get_ad():
    """获取广告"""
    try:
        position_code = request.args.get('position_code', 'home_banner')
        user_id = request.args.get('user_id', type=int)
        ip_address = request.remote_addr
        user_agent = request.headers.get('User-Agent', '')
        
        now = datetime.datetime.now()
        
        query = '''
            SELECT a.*, p.width, p.height
            FROM advertisement a
            LEFT JOIN ad_position p ON a.position_code = p.code
            WHERE a.position_code = %s
            AND a.status = 'active'
            AND (a.start_time IS NULL OR a.start_time <= %s)
            AND (a.end_time IS NULL OR a.end_time >= %s)
            ORDER BY a.priority DESC, a.created_at DESC
            LIMIT 1
        '''
        
        ad = db.query_one(query, (position_code, now, now))
        
        if ad:
            db.execute('''
                INSERT INTO ad_statistics (ad_id, user_id, action, ip_address, user_agent, created_at)
                VALUES (%s, %s, 'view', %s, %s, %s)
            ''', (ad['id'], user_id, ip_address, user_agent, now))
            
            db.execute('''
                UPDATE advertisement SET view_count = view_count + 1 WHERE id = %s
            ''', (ad['id'],))
            
            return jsonify({
                'code': 0,
                'message': 'success',
                'data': {
                    'ad': ad
                }
            })
        else:
            return jsonify({
                'code': 0,
                'message': 'success',
                'data': {
                    'ad': None
                }
            })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取广告失败: {str(e)}'
        }), 500


@app.route('/click', methods=['POST'])
def record_click():
    """记录广告点击"""
    try:
        data = request.get_json()
        ad_id = data.get('ad_id')
        user_id = data.get('user_id', type=int)
        ip_address = request.remote_addr
        user_agent = request.headers.get('User-Agent', '')
        
        if not ad_id:
            return jsonify({
                'code': 400,
                'message': '广告ID不能为空'
            }), 400
        
        now = datetime.datetime.now()
        
        db.execute('''
            INSERT INTO ad_statistics (ad_id, user_id, action, ip_address, user_agent, created_at)
            VALUES (%s, %s, 'click', %s, %s, %s)
        ''', (ad_id, user_id, ip_address, user_agent, now))
        
        db.execute('''
            UPDATE advertisement SET click_count = click_count + 1 WHERE id = %s
        ''', (ad_id,))
        
        return jsonify({
            'code': 0,
            'message': 'success'
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'记录点击失败: {str(e)}'
        }), 500


@app.route('/splash', methods=['GET'])
def get_splash_ad():
    """获取开屏广告"""
    try:
        user_id = request.args.get('user_id', type=int)
        ip_address = request.remote_addr
        user_agent = request.headers.get('User-Agent', '')
        
        now = datetime.datetime.now()
        
        query = '''
            SELECT a.*, p.width, p.height
            FROM advertisement a
            LEFT JOIN ad_position p ON a.position_code = p.code
            WHERE a.ad_type = 'splash'
            AND a.status = 'active'
            AND (a.start_time IS NULL OR a.start_time <= %s)
            AND (a.end_time IS NULL OR a.end_time >= %s)
            ORDER BY a.priority DESC, a.created_at DESC
            LIMIT 1
        '''
        
        ad = db.query_one(query, (now, now))
        
        if ad:
            db.execute('''
                INSERT INTO ad_statistics (ad_id, user_id, action, ip_address, user_agent, created_at)
                VALUES (%s, %s, 'view', %s, %s, %s)
            ''', (ad['id'], user_id, ip_address, user_agent, now))
            
            db.execute('''
                UPDATE advertisement SET view_count = view_count + 1 WHERE id = %s
            ''', (ad['id'],))
            
            return jsonify({
                'code': 0,
                'message': 'success',
                'data': {
                    'ad': ad
                }
            })
        else:
            return jsonify({
                'code': 0,
                'message': 'success',
                'data': {
                    'ad': None
                }
            })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取开屏广告失败: {str(e)}'
        }), 500


@app.route('/list', methods=['GET'])
def get_ad_list():
    """获取广告列表（用于轮播等场景）"""
    try:
        position_code = request.args.get('position_code', 'home_banner')
        limit = request.args.get('limit', 5, type=int)
        user_id = request.args.get('user_id', type=int)
        ip_address = request.remote_addr
        user_agent = request.headers.get('User-Agent', '')
        
        now = datetime.datetime.now()
        
        query = '''
            SELECT a.*, p.width, p.height
            FROM advertisement a
            LEFT JOIN ad_position p ON a.position_code = p.code
            WHERE a.position_code = %s
            AND a.status = 'active'
            AND (a.start_time IS NULL OR a.start_time <= %s)
            AND (a.end_time IS NULL OR a.end_time >= %s)
            ORDER BY a.priority DESC, a.created_at DESC
            LIMIT %s
        '''
        
        ads = db.query(query, (position_code, now, now, limit))
        
        for ad in ads:
            db.execute('''
                INSERT INTO ad_statistics (ad_id, user_id, action, ip_address, user_agent, created_at)
                VALUES (%s, %s, 'view', %s, %s, %s)
            ''', (ad['id'], user_id, ip_address, user_agent, now))
            
            db.execute('''
                UPDATE advertisement SET view_count = view_count + 1 WHERE id = %s
            ''', (ad['id'],))
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'ads': ads
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取广告列表失败: {str(e)}'
        }), 500
