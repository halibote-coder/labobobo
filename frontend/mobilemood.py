# mobilemood.py - 手机端动态API
import datetime
import os
import uuid
import re
from flask import Blueprint, request, jsonify, render_template, current_app
from werkzeug.utils import secure_filename
from core.config import BaseMySql
from frontend.mobileauth import token_required
import json

app = Blueprint('mobilemood', __name__, url_prefix='/mobilemood')
db = BaseMySql()

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}


FORBIDDEN_WORDS = [
    '傻逼', '操你妈', '妈的', '死全家', '杀全家', '去死', '操你', '他妈',
    '傻B', 'SB', '傻b', '草泥马', '法轮', '法轮功', '邪教',
    '毒品', '冰毒', '海洛因', '大麻', '摇头丸', 'K粉', '麻古',
    '赌博', '赌球', '博彩', '六合彩', '时时彩', '百家乐', '轮盘',
    '色情', '黄色', '裸聊', '性交', '做爱', '卖淫', '嫖娼',
    '诈骗', '骗钱', '钓鱼', '黑客', '木马', '病毒', '盗号',
    '恐怖', '爆炸', '炸弹', '砍杀', '血腥', '暴力', '杀人',
    '自杀', '自残', '跳楼', '割腕', '上吊', '服毒',
    '卖枪', '买枪', '枪支', '弹药', '炸药', '雷管'
]


def check_forbidden_words(content):
    if not content:
        return False, None
    
    content_lower = content.lower()
    for word in FORBIDDEN_WORDS:
        if word.lower() in content_lower:
            return True, word
    return False, None


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_image(file):
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        ext = filename.rsplit('.', 1)[1].lower()
        unique_filename = f"{uuid.uuid4().hex}.{ext}"

        upload_folder = os.path.join(current_app.root_path, 'static', 'uploads', 'images')
        os.makedirs(upload_folder, exist_ok=True)

        filepath = os.path.join(upload_folder, unique_filename)
        file.save(filepath)

        return f"/static/uploads/images/{unique_filename}"
    return None


def extract_topics(content):
    """从内容中提取话题标签 #话题"""
    if not content:
        return []
    
    topics = re.findall(r'#([^\s#]+)', content)
    return list(set(topics))


def extract_mentions(content):
    """从内容中提取@提及 @用户名"""
    if not content:
        return []
    
    mentions = re.findall(r'@([^\s@]+)', content)
    return list(set(mentions))


def get_user_id_by_username(username):
    """根据用户名获取用户ID"""
    try:
        user = db.query_one('SELECT id FROM users WHERE username = %s', (username,))
        return user['id'] if user else None
    except Exception as e:
        print(f"获取用户ID失败: {str(e)}")
        return None


def send_mention_notification(mentioned_user_id, mentioning_user_id, mood_id, mentioning_username):
    """发送@提及通知"""
    try:
        content = f"@{mentioning_username} 在动态中提到了你"
        
        notification_data = {
            'sender_id': mentioning_user_id,
            'receiver_id': mentioned_user_id,
            'subject': '提及通知',
            'content': content,
            'is_read': 0,
            'is_deleted_by_sender': 0,
            'is_deleted_by_receiver': 0,
            'created_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        db.insert('messages', notification_data)
        return True
    except Exception as e:
        print(f"发送提及通知失败: {str(e)}")
        return False


def increment_view_count(mood_id, user_id):
    try:
        last_id = db.insert('mood_views', {
            'mood_id': mood_id,
            'user_id': user_id,
            'created_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }, ignore_duplicate=True)
        
        if last_id > 0:
            db.execute('UPDATE mood SET views = views + 1 WHERE id = %s', (mood_id,))
            return True
        return False
    except Exception as e:
        print(f"增加浏览次数失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

@app.route('/index')
def index():
    """首页"""
    return render_template('mobile_mood.html')


@app.route('/list', methods=['GET'])
@token_required
def get_mood(current_user):
    try:
        userid = request.args.get('userid', type=int)
        topic = request.args.get('topic', '')
        current_user_id = current_user['id']

        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('pageSize', 10, type=int)
        offset = (page - 1) * page_size

        if topic:
            query = '''
                    SELECT m.*,
                           u.username,
                           u.avatar,
                           u.email,
                           EXISTS(SELECT 1 FROM mood_likes WHERE mood_id = m.id AND user_id = %s) as is_liked
                    FROM mood m
                             LEFT JOIN users u ON m.user_id = u.id
                             LEFT JOIN mood_topics mt ON m.id = mt.mood_id
                    WHERE mt.topic = %s
                      AND (
                          m.user_id = %s
                          OR (
                              EXISTS(SELECT 1 FROM user_friends WHERE user_id = %s AND friend_id = m.user_id AND status = 'accepted')
                              AND m.visibility IN ('public', 'friends')
                          )
                          OR (
                              NOT EXISTS(SELECT 1 FROM user_friends WHERE user_id = %s AND friend_id = m.user_id AND status = 'accepted')
                              AND m.visibility = 'public'
                          )
                      )
                    ORDER BY m.created_at DESC
                        LIMIT %s
                        OFFSET %s
                    '''

            moods = db.query(query, (
                current_user_id,
                topic,
                current_user_id,
                current_user_id,
                current_user_id,
                page_size + 1,
                offset
            ))
        elif userid:
            query = '''
                    SELECT m.*,
                           u.username,
                           u.avatar,
                           u.email,
                           EXISTS(SELECT 1 FROM mood_likes WHERE mood_id = m.id AND user_id = %s) as is_liked
                    FROM mood m
                             LEFT JOIN users u ON m.user_id = u.id
                    WHERE m.user_id = %s
                      AND (
                          %s = %s
                          OR (
                              EXISTS(SELECT 1 FROM user_friends WHERE user_id = %s AND friend_id = %s AND status = 'accepted')
                              AND m.visibility IN ('public', 'friends')
                          )
                          OR (
                              NOT EXISTS(SELECT 1 FROM user_friends WHERE user_id = %s AND friend_id = %s AND status = 'accepted')
                              AND m.visibility = 'public'
                          )
                      )
                    ORDER BY m.created_at DESC
                        LIMIT %s
                        OFFSET %s
                    '''

            moods = db.query(query, (
                current_user_id,
                userid,
                current_user_id,
                userid,
                current_user_id,
                userid,
                current_user_id,
                userid,
                page_size + 1,
                offset
            ))
        else:
            query = '''
                    SELECT m.*,
                           u.username,
                           u.avatar,
                           u.email,
                           EXISTS(SELECT 1 FROM mood_likes WHERE mood_id = m.id AND user_id = %s) as is_liked
                    FROM mood m
                             LEFT JOIN users u ON m.user_id = u.id
                    WHERE (
                          m.user_id = %s
                          OR (
                              EXISTS(SELECT 1 FROM user_friends WHERE user_id = %s AND friend_id = m.user_id AND status = 'accepted')
                              AND m.visibility IN ('public', 'friends')
                          )
                          OR (
                              NOT EXISTS(SELECT 1 FROM user_friends WHERE user_id = %s AND friend_id = m.user_id AND status = 'accepted')
                              AND m.visibility = 'public'
                          )
                      )
                    ORDER BY m.created_at DESC
                        LIMIT %s
                        OFFSET %s
                    '''

            moods = db.query(query, (
                current_user_id,
                current_user_id,
                current_user_id,
                current_user_id,
                page_size + 1,
                offset
            ))

        has_more = len(moods) > page_size
        if has_more:
            moods = moods[:page_size]

        if page == 1:
            for mood in moods:
                increment_view_count(mood['id'], current_user_id)

        result = []
        for mood in moods:
            images = []
            if mood.get('images'):
                try:
                    images = json.loads(mood['images'])
                except json.JSONDecodeError:
                    try:
                        images = eval(mood['images']) if mood['images'] else []
                    except:
                        images = []
            elif isinstance(mood.get('images'), list):
                images = mood['images']
            else:
                images = []

            topics_query = 'SELECT topic FROM mood_topics WHERE mood_id = %s'
            topics = db.query(topics_query, (mood['id'],))
            topic_list = [t['topic'] for t in topics]

            mentions_query = '''
                SELECT mm.mentioned_user_id, u.username
                FROM mood_mentions mm
                LEFT JOIN users u ON mm.mentioned_user_id = u.id
                WHERE mm.mood_id = %s
            '''
            mentions = db.query(mentions_query, (mood['id'],))

            comments_query = '''
                             SELECT mc.*, u.username, u.avatar
                             FROM mood_comments mc
                                      LEFT JOIN users u ON mc.user_id = u.id
                             WHERE mc.mood_id = %s
                             ORDER BY mc.created_at ASC LIMIT 10
                             '''
            comments = db.query(comments_query, (mood['id'],))

            mood_data = {
                'id': mood['id'],
                'content': mood['content'],
                'images': images,
                'location': mood.get('location', ''),
                'visibility': mood.get('visibility', 'public'),
                'created_at': mood['created_at'].isoformat() if mood.get('created_at') and hasattr(mood['created_at'], 'isoformat') else mood.get('created_at'),
                'updated_at': mood['updated_at'].isoformat() if mood.get('updated_at') and hasattr(mood['updated_at'], 'isoformat') else mood.get('updated_at'),
                'user_id': mood['user_id'],
                'username': mood['username'],
                'avatar': mood['avatar'],
                'email': mood['email'],
                'likes': mood.get('likes', 0) or 0,
                'is_liked': bool(mood.get('is_liked', 0)),
                'comments_count': mood.get('comments', 0) or 0,
                'views': mood.get('views', 0) or 0,
                'comments': comments,
                'topics': topic_list,
                'mentions': mentions
            }
            result.append(mood_data)

        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'moods': result,
                'has_more': has_more
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取心情列表失败: {str(e)}',
            'data': {'moods': [], 'has_more': False}
        }), 500


@app.route('/insertmood', methods=['POST'])
@token_required
def create_mood(current_user):
    try:
        user_id = current_user['id']

        content = request.form.get('content', '').strip()
        location = request.form.get('location', '')
        visibility = request.form.get('visibility', 'public')

        if not content:
            return jsonify({
                'code': 400,
                'message': '心情内容不能为空',
                'data': None
            }), 400

        has_forbidden, forbidden_word = check_forbidden_words(content)
        if has_forbidden:
            return jsonify({
                'code': 400,
                'message': f'内容包含违禁词"{forbidden_word}"，请修改后重新提交',
                'data': None
            }), 400

        image_urls = []

        files = []
        for file_key in request.files:
            file_list = request.files.getlist(file_key)
            files.extend(file_list)

        if not files and 'images' in request.files:
            files = request.files.getlist('images')

        for file in files:
            if file and file.filename:
                image_url = save_image(file)
                if image_url:
                    image_urls.append(image_url)

        uploaded_images = request.form.get('uploaded_images', '')
        if uploaded_images:
            try:
                uploaded_list = json.loads(uploaded_images)
                if isinstance(uploaded_list, list):
                    image_urls.extend(uploaded_list)
            except:
                pass

        topics = extract_topics(content)
        mentions = extract_mentions(content)

        new_mood = {
            'content': content,
            'images': json.dumps(image_urls) if image_urls else None,
            'location': location if location else None,
            'visibility': visibility,
            'user_id': user_id,
            'likes': 0,
            'comments': 0,
            'created_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

        mood_id = db.insert('mood', new_mood)
        new_mood['id'] = mood_id

        for topic in topics:
            db.insert('mood_topics', {
                'mood_id': mood_id,
                'topic': topic,
                'created_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })

        mentioned_user_ids = []
        for mention in mentions:
            mentioned_user_id = get_user_id_by_username(mention)
            if mentioned_user_id and mentioned_user_id not in mentioned_user_ids:
                mentioned_user_ids.append(mentioned_user_id)
                db.insert('mood_mentions', {
                    'mood_id': mood_id,
                    'mentioned_user_id': mentioned_user_id,
                    'mentioning_user_id': user_id,
                    'is_notified': 0,
                    'created_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                })

        for mentioned_user_id in mentioned_user_ids:
            send_mention_notification(mentioned_user_id, user_id, mood_id, current_user.get('username', '未知用户'))

        try:
            from frontend.achievements import record_mood_post_achievement
            record_mood_post_achievement(user_id)
        except Exception as e:
            print(f"记录发布动态成就失败: {str(e)}")

        user_query = 'SELECT username, avatar, email FROM users WHERE id = %s'
        user_info = db.query_one(user_query, (user_id,))

        if user_info:
            new_mood.update(user_info)

        new_mood['is_liked'] = False
        new_mood['comments'] = []
        new_mood['topics'] = topics
        new_mood['mentions'] = mentions

        if 'images' in new_mood and new_mood['images']:
            new_mood['images'] = json.loads(new_mood['images'])
        else:
            new_mood['images'] = []

        return jsonify({
            'code': 0,
            'message': '发布成功',
            'data': new_mood
        })

    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'发布失败: {str(e)}',
            'data': None
        }), 500


@app.route('/updatemood/<int:mood_id>', methods=['PUT'])
@token_required
def update_mood(current_user, mood_id):
    try:
        user_id = current_user['id']

        mood = db.query_one('SELECT * FROM mood WHERE id = %s', (mood_id,))
        if not mood:
            return jsonify({
                'code': 404,
                'message': '动态不存在',
                'data': None
            }), 404

        if mood['user_id'] != user_id:
            return jsonify({
                'code': 403,
                'message': '无权修改此动态',
                'data': None
            }), 403

        content = request.form.get('content', '').strip()
        location = request.form.get('location', '')
        visibility = request.form.get('visibility', 'public')

        if not content:
            return jsonify({
                'code': 400,
                'message': '心情内容不能为空',
                'data': None
            }), 400

        has_forbidden, forbidden_word = check_forbidden_words(content)
        if has_forbidden:
            return jsonify({
                'code': 400,
                'message': f'内容包含违禁词"{forbidden_word}"，请修改后重新提交',
                'data': None
            }), 400

        image_urls = []

        files = []
        for file_key in request.files:
            file_list = request.files.getlist(file_key)
            files.extend(file_list)

        if not files and 'images' in request.files:
            files = request.files.getlist('images')

        for file in files:
            if file and file.filename:
                image_url = save_image(file)
                if image_url:
                    image_urls.append(image_url)

        uploaded_images = request.form.get('uploaded_images', '')
        if uploaded_images:
            try:
                uploaded_list = json.loads(uploaded_images)
                if isinstance(uploaded_list, list):
                    image_urls.extend(uploaded_list)
            except:
                pass

        topics = extract_topics(content)
        mentions = extract_mentions(content)

        update_data = {
            'content': content,
            'images': json.dumps(image_urls) if image_urls else None,
            'location': location if location else None,
            'visibility': visibility,
            'updated_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

        db.update('mood', update_data, where='id = %s', where_params=(mood_id,))

        db.delete_one('mood_topics', where='mood_id = %s', where_params=(mood_id,))
        for topic in topics:
            db.insert('mood_topics', {
                'mood_id': mood_id,
                'topic': topic,
                'created_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })

        existing_mentions = db.query('SELECT mentioned_user_id FROM mood_mentions WHERE mood_id = %s', (mood_id,))
        existing_mentioned_ids = [m['mentioned_user_id'] for m in existing_mentions]

        mentioned_user_ids = []
        for mention in mentions:
            mentioned_user_id = get_user_id_by_username(mention)
            if mentioned_user_id and mentioned_user_id not in existing_mentioned_ids:
                existing_mentioned_ids.append(mentioned_user_id)
                mentioned_user_ids.append(mentioned_user_id)
                db.insert('mood_mentions', {
                    'mood_id': mood_id,
                    'mentioned_user_id': mentioned_user_id,
                    'mentioning_user_id': user_id,
                    'is_notified': 0,
                    'created_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                })

        for mentioned_user_id in mentioned_user_ids:
            send_mention_notification(mentioned_user_id, user_id, mood_id, current_user.get('username', '未知用户'))

        user_query = 'SELECT username, avatar, email FROM users WHERE id = %s'
        user_info = db.query_one(user_query, (user_id,))

        updated_mood = {
            'id': mood_id,
            'content': content,
            'images': image_urls,
            'location': location if location else '',
            'visibility': visibility,
            'created_at': mood['created_at'].strftime('%Y-%m-%d %H:%M:%S') if mood.get('created_at') and hasattr(mood['created_at'], 'strftime') else mood.get('created_at'),
            'updated_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'user_id': user_id,
            'likes': mood.get('likes', 0) or 0,
            'comments': mood.get('comments', 0) or 0,
            'views': mood.get('views', 0) or 0
        }

        if user_info:
            updated_mood.update(user_info)

        updated_mood['is_liked'] = False
        updated_mood['comments'] = []
        updated_mood['topics'] = topics
        updated_mood['mentions'] = mentions

        return jsonify({
            'code': 0,
            'message': '修改成功',
            'data': updated_mood
        })

    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'修改失败: {str(e)}',
            'data': None
        }), 500


@app.route('/deletemood/<int:mood_id>', methods=['DELETE'])
@token_required
def delete_mood(current_user, mood_id):
    try:
        user_id = current_user['id']

        mood = db.query_one('SELECT * FROM mood WHERE id = %s', (mood_id,))
        if not mood:
            return jsonify({
                'code': 404,
                'message': '动态不存在',
                'data': None
            }), 404

        if mood['user_id'] != user_id:
            return jsonify({
                'code': 403,
                'message': '无权删除此动态',
                'data': None
            }), 403

        db.delete_one('mood', where='id = %s', where_params=(mood_id,))

        return jsonify({
            'code': 0,
            'message': '删除成功',
            'data': {'id': mood_id}
        })

    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'删除失败: {str(e)}',
            'data': None
        }), 500


@app.route('/like/<int:mood_id>', methods=['POST'])
@token_required
def like_mood(current_user, mood_id):
    try:
        user_id = current_user['id']

        mood = db.query_one('SELECT * FROM mood WHERE id = %s', (mood_id,))
        if not mood:
            return jsonify({
                'code': 404,
                'message': '动态不存在',
                'data': None
            }), 404

        existing_like = db.query_one('SELECT * FROM mood_likes WHERE mood_id = %s AND user_id = %s', (mood_id, user_id))

        if existing_like:
            db.delete_one('mood_likes', where='mood_id = %s AND user_id = %s', where_params=(mood_id, user_id))
            db.execute('UPDATE mood SET likes = likes - 1 WHERE id = %s', (mood_id,))
            is_liked = False
        else:
            db.insert('mood_likes', {'mood_id': mood_id, 'user_id': user_id, 'created_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')})
            db.execute('UPDATE mood SET likes = likes + 1 WHERE id = %s', (mood_id,))
            is_liked = True

        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'mood_id': mood_id,
                'is_liked': is_liked,
                'likes': mood.get('likes', 0) + (1 if is_liked else -1)
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'操作失败: {str(e)}',
            'data': None
        }), 500


@app.route('/comment/<int:mood_id>', methods=['POST'])
@token_required
def comment_mood(current_user, mood_id):
    try:
        user_id = current_user['id']

        mood = db.query_one('SELECT * FROM mood WHERE id = %s', (mood_id,))
        if not mood:
            return jsonify({
                'code': 404,
                'message': '动态不存在',
                'data': None
            }), 404

        data = request.get_json()
        content = data.get('content', '').strip()

        if not content:
            return jsonify({
                'code': 400,
                'message': '评论内容不能为空',
                'data': None
            }), 400

        comment = {
            'mood_id': mood_id,
            'user_id': user_id,
            'content': content,
            'created_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

        comment_id = db.insert('mood_comments', comment)
        comment['id'] = comment_id

        user = db.query_one('SELECT username, avatar FROM users WHERE id = %s', (user_id,))
        comment.update(user)

        db.execute('UPDATE mood SET comments = comments + 1 WHERE id = %s', (mood_id,))

        return jsonify({
            'code': 0,
            'message': '评论成功',
            'data': comment
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'评论失败: {str(e)}',
            'data': None
        }), 500


@app.route('/comments/<int:mood_id>', methods=['GET'])
@token_required
def get_mood_comments(current_user, mood_id):
    try:
        user_id = current_user['id']
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('pageSize', 20, type=int)
        offset = (page - 1) * page_size

        comments = db.query('''
            SELECT mc.*, u.username, u.avatar,
                   (SELECT COUNT(*) FROM comment_likes WHERE comment_id = mc.id) as likes,
                   (SELECT COUNT(*) FROM comment_likes WHERE comment_id = mc.id AND user_id = %s) > 0 as is_liked
            FROM mood_comments mc
            LEFT JOIN users u ON mc.user_id = u.id
            WHERE mc.mood_id = %s
            ORDER BY mc.created_at DESC
            LIMIT %s OFFSET %s
        ''', (user_id, mood_id, page_size, offset))

        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'comments': comments,
                'has_more': len(comments) == page_size
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取评论失败: {str(e)}',
            'data': {'comments': [], 'has_more': False}
        }), 500


@app.route('/comment/<int:comment_id>', methods=['DELETE'])
@token_required
def delete_comment(current_user, comment_id):
    try:
        user_id = current_user['id']

        comment = db.query_one('SELECT * FROM mood_comments WHERE id = %s', (comment_id,))
        if not comment:
            return jsonify({
                'code': 404,
                'message': '评论不存在',
                'data': None
            }), 404

        if comment['user_id'] != user_id:
            return jsonify({
                'code': 403,
                'message': '无权删除此评论',
                'data': None
            }), 403

        db.delete_one('mood_comments', where='id = %s', where_params=(comment_id,))

        db.execute('UPDATE mood SET comments = comments - 1 WHERE id = %s', (comment['mood_id'],))

        return jsonify({
            'code': 0,
            'message': '删除成功',
            'data': {'id': comment_id}
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'删除失败: {str(e)}',
            'data': None
        }), 500


@app.route('/comment/like/<int:comment_id>', methods=['POST'])
@token_required
def like_comment(current_user, comment_id):
    try:
        user_id = current_user['id']

        comment = db.query_one('SELECT * FROM mood_comments WHERE id = %s', (comment_id,))
        if not comment:
            return jsonify({
                'code': 404,
                'message': '评论不存在',
                'data': None
            }), 404

        existing_like = db.query_one(
            'SELECT * FROM comment_likes WHERE comment_id = %s AND user_id = %s',
            (comment_id, user_id)
        )

        if existing_like:
            db.execute('DELETE FROM comment_likes WHERE comment_id = %s AND user_id = %s', (comment_id, user_id))
            db.execute('UPDATE mood_comments SET likes = likes - 1 WHERE id = %s', (comment_id,))
            is_liked = False
        else:
            db.insert('comment_likes', {
                'comment_id': comment_id,
                'user_id': user_id
            })
            db.execute('UPDATE mood_comments SET likes = likes + 1 WHERE id = %s', (comment_id,))
            is_liked = True

        updated_comment = db.query_one('SELECT likes FROM mood_comments WHERE id = %s', (comment_id,))

        return jsonify({
            'code': 0,
            'message': '操作成功',
            'data': {
                'is_liked': is_liked,
                'likes': updated_comment['likes'] if updated_comment else 0
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'操作失败: {str(e)}',
            'data': None
        }), 500
