# mood.py
import datetime
import os
import uuid
from flask import Blueprint, request, jsonify, render_template, current_app
from werkzeug.utils import secure_filename
from core.config import BaseMySql
from frontend.auth import token_required
import json

app = Blueprint('mood', __name__, url_prefix='/mood')
db = BaseMySql()

# 允许上传的文件类型
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}


# 违禁词列表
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
    """检查内容是否包含违禁词"""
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
    """保存图片到服务器"""
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # 生成唯一文件名
        ext = filename.rsplit('.', 1)[1].lower()
        unique_filename = f"{uuid.uuid4().hex}.{ext}"

        # 保存到 uploads/images 目录
        upload_folder = os.path.join(current_app.root_path, 'static', 'uploads', 'images')
        os.makedirs(upload_folder, exist_ok=True)

        filepath = os.path.join(upload_folder, unique_filename)
        file.save(filepath)

        return f"/static/uploads/images/{unique_filename}"
    return None


def increment_view_count(mood_id, user_id):
    """增加动态浏览次数"""
    try:
        # 记录浏览记录（使用 ignore_duplicate 忽略重复键错误）
        last_id = db.insert('mood_views', {
            'mood_id': mood_id,
            'user_id': user_id,
            'created_at': datetime.datetime.now()
        }, ignore_duplicate=True)
        
        # 如果插入成功（last_id > 0），说明是新记录，增加浏览次数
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
    return render_template('moodlist.html')


@app.route('/mobile')
def mobile():
    """手机端首页"""
    return render_template('mobile_mood.html')


@app.route('/mobile/publish')
def mobile_publish():
    """手机端发布动态"""
    return render_template('mobile_publish.html')


@app.route('/mobile/friends')
def mobile_friends():
    """手机端好友"""
    return render_template('mobile_friends.html')


@app.route('/mobile/profile')
def mobile_profile():
    """手机端个人主页"""
    return render_template('mobile_user_profile.html')


@app.route('/mobile/visit')
def mobile_visit():
    """手机端访问他人主页"""
    return render_template('mobile_visit.html')


@app.route('/mobile/auth')
def mobile_auth():
    """手机端登录注册"""
    return render_template('mobile_auth.html')


# 获取心情列表（支持分页，自己和好友的心情）
@app.route('/list', methods=['GET'])
@token_required
def get_mood(current_user):
    try:
        userid = request.args.get('userid', type=int)  # 指定用户ID，用于查看特定用户的动态
        current_user_id = current_user['id']

        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('pageSize', 10, type=int)
        offset = (page - 1) * page_size

        if userid:
            # 查询指定用户的动态（访问用户主页）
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
                          -- 访问自己的主页：可以看到所有动态
                          %s = %s
                          -- 访问好友的主页：可以看到公开和好友可见的动态
                          OR (
                              EXISTS(SELECT 1 FROM user_friends WHERE user_id = %s AND friend_id = %s AND status = 'accepted')
                              AND m.visibility IN ('public', 'friends')
                          )
                          -- 访问非好友的主页：只能看到公开的动态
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
                current_user_id,  # 用于点赞状态查询
                userid,  # 被查询用户的ID
                current_user_id,  # 当前用户ID，用于判断是否是访问自己的主页
                userid,  # 被查询用户ID，用于判断是否是访问自己的主页
                current_user_id,  # 当前用户ID，用于判断好友关系
                userid,  # 被查询用户ID，用于判断好友关系
                current_user_id,  # 当前用户ID，用于判断非好友关系
                userid,  # 被查询用户ID，用于判断非好友关系
                page_size + 1,  # 限制数量
                offset  # 偏移量
            ))
        else:
            # 查询所有动态（朋友圈）
            query = '''
                    SELECT m.*,
                           u.username,
                           u.avatar,
                           u.email,
                           EXISTS(SELECT 1 FROM mood_likes WHERE mood_id = m.id AND user_id = %s) as is_liked
                    FROM mood m
                             LEFT JOIN users u ON m.user_id = u.id
                    WHERE (
                          -- 自己的所有动态
                          m.user_id = %s
                          -- 好友的公开和好友可见动态
                          OR (
                              EXISTS(SELECT 1 FROM user_friends WHERE user_id = %s AND friend_id = m.user_id AND status = 'accepted')
                              AND m.visibility IN ('public', 'friends')
                          )
                          -- 非好友的公开动态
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
                current_user_id,  # 用于点赞状态查询
                current_user_id,  # 自己的ID
                current_user_id,  # 当前用户ID，用于判断好友关系
                current_user_id,  # 当前用户ID，用于判断非好友关系
                page_size + 1,  # 限制数量
                offset  # 偏移量
            ))

        # 判断是否有更多数据
        has_more = len(moods) > page_size
        if has_more:
            moods = moods[:page_size]

        # 增加浏览次数
        for mood in moods:
            increment_view_count(mood['id'], current_user_id)

        # 处理心情数据
        result = []
        for mood in moods:
            # 解析图片
            images = []
            if mood.get('images'):
                try:
                    # 先尝试直接加载JSON
                    images = json.loads(mood['images'])
                except json.JSONDecodeError:
                    # 如果不是JSON，可能是字符串格式
                    try:
                        # 尝试用Python的eval解析（不推荐，这里只是为了兼容）
                        images = eval(mood['images']) if mood['images'] else []
                    except:
                        images = []
            elif isinstance(mood.get('images'), list):
                images = mood['images']
            else:
                images = []

            # 查询评论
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
                'created_at': mood['created_at'].isoformat() if mood.get('created_at') else None,
                'updated_at': mood['updated_at'].isoformat() if mood.get('updated_at') else None,
                'user_id': mood['user_id'],
                'username': mood['username'],
                'avatar': mood['avatar'],
                'email': mood['email'],
                'likes': mood.get('likes', 0) or 0,
                'is_liked': bool(mood.get('is_liked', 0)),
                'comments_count': mood.get('comments', 0) or 0,
                'views': mood.get('views', 0) or 0,
                'comments': comments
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


# 获取心情列表（支持分页，查看其他人个人主页的心情）
@app.route('/visit', methods=['GET'])
@token_required
def get_visit_mood(current_user):
    try:
        visited_user_id = request.args.get('userid', current_user['id'], type=int)  # 被访问用户的ID
        current_user_id = current_user['id']  # 当前登录用户的ID

        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('pageSize', 10, type=int)
        offset = (page - 1) * page_size

        # 查询心情数据，包括用户信息和点赞状态，添加可见性过滤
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
                      -- 访问自己的主页：可以看到所有动态
                      %s = %s
                      -- 访问好友的主页：可以看到公开和好友可见的动态
                      OR (
                          EXISTS(SELECT 1 FROM user_friends WHERE user_id = %s AND friend_id = %s AND status = 'accepted')
                          AND m.visibility IN ('public', 'friends')
                      )
                      -- 访问非好友的主页：只能看到公开的动态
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
            current_user_id,  # 用于点赞状态查询
            visited_user_id,  # 被访问用户的ID
            current_user_id,  # 当前用户ID，用于判断是否是访问自己的主页
            visited_user_id,  # 被访问用户ID，用于判断是否是访问自己的主页
            current_user_id,  # 当前用户ID，用于判断好友关系
            visited_user_id,  # 被访问用户ID，用于判断好友关系
            current_user_id,  # 当前用户ID，用于判断非好友关系
            visited_user_id,  # 被访问用户ID，用于判断非好友关系
            page_size + 1,  # 限制数量
            offset  # 偏移量
        ))

        # 判断是否有更多数据
        has_more = len(moods) > page_size
        if has_more:
            moods = moods[:page_size]

        # 增加浏览次数
        for mood in moods:
            increment_view_count(mood['id'], current_user_id)

        # 处理心情数据
        result = []
        for mood in moods:
            # 解析图片
            images = []
            if mood.get('images'):
                try:
                    # 先尝试直接加载JSON
                    images = json.loads(mood['images'])
                except json.JSONDecodeError:
                    # 如果不是JSON，可能是字符串格式
                    try:
                        # 尝试用Python的eval解析（不推荐，这里只是为了兼容）
                        images = eval(mood['images']) if mood['images'] else []
                    except:
                        images = []
            elif isinstance(mood.get('images'), list):
                images = mood['images']
            else:
                images = []

            # 查询评论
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
                'created_at': mood['created_at'].isoformat() if mood.get('created_at') else None,
                'updated_at': mood['updated_at'].isoformat() if mood.get('updated_at') else None,
                'user_id': mood['user_id'],
                'username': mood['username'],
                'avatar': mood['avatar'],
                'email': mood['email'],
                'likes': mood.get('likes', 0) or 0,
                'is_liked': bool(mood.get('is_liked', 0)),
                'comments_count': mood.get('comments', 0) or 0,
                'views': mood.get('views', 0) or 0,
                'comments': comments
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


# 创建心情
@app.route('/insertmood', methods=['POST'])
@token_required
def create_mood(current_user):
    try:
        user_id = current_user['id']

        # 获取表单数据
        content = request.form.get('content', '').strip()
        location = request.form.get('location', '')
        visibility = request.form.get('visibility', 'public')  # 默认全部可见

        if not content:
            return jsonify({
                'code': 400,
                'message': '心情内容不能为空',
                'data': None
            }), 400

        # 检查违禁词
        has_forbidden, forbidden_word = check_forbidden_words(content)
        if has_forbidden:
            return jsonify({
                'code': 400,
                'message': f'内容包含违禁词"{forbidden_word}"，请修改后重新提交',
                'data': None
            }), 400

        # 处理上传的图片
        image_urls = []

        # 获取所有上传的文件
        # 注意：这里使用 'images[]' 而不是 'images' 来获取多个文件
        files = []
        for file_key in request.files:
            file_list = request.files.getlist(file_key)
            files.extend(file_list)

        # 如果 files 为空，尝试获取 'images' 字段
        if not files and 'images' in request.files:
            files = request.files.getlist('images')

        for file in files:
            if file and file.filename:
                image_url = save_image(file)
                if image_url:
                    image_urls.append(image_url)

        # 检查是否已有上传的图片URL（前端可能先上传图片，然后传递URL）
        uploaded_images = request.form.get('uploaded_images', '')
        if uploaded_images:
            try:
                uploaded_list = json.loads(uploaded_images)
                if isinstance(uploaded_list, list):
                    image_urls.extend(uploaded_list)
            except:
                pass

        # 保存心情
        new_mood = {
            'content': content,
            'images': json.dumps(image_urls) if image_urls else None,
            'location': location if location else None,
            'visibility': visibility,
            'user_id': user_id,
            'likes': 0,
            'comments': 0,
            'created_at': datetime.datetime.now(),
            'updated_at': datetime.datetime.now()
        }

        mood_id = db.insert('mood', new_mood)
        new_mood['id'] = mood_id

        # 记录发布动态成就
        try:
            from frontend.achievements import record_mood_post_achievement
            record_mood_post_achievement(user_id)
        except Exception as e:
            print(f"记录发布动态成就失败: {str(e)}")

        # 获取完整的用户信息
        user_query = 'SELECT username, avatar, email FROM users WHERE id = %s'
        user_info = db.query_one(user_query, (user_id,))

        if user_info:
            new_mood.update(user_info)

        new_mood['is_liked'] = False
        new_mood['comments'] = []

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


# 更新心情
@app.route('/updatemood/<int:mood_id>', methods=['PUT'])
@token_required
def update_mood(current_user, mood_id):
    try:
        user_id = current_user['id']

        # 检查心情是否存在
        mood = db.query_one('SELECT * FROM mood WHERE id = %s AND user_id = %s', (mood_id, user_id))
        if not mood:
            return jsonify({
                'code': 404,
                'message': '心情不存在',
                'data': None
            }), 404

        data = request.get_json()

        # 检查违禁词
        new_content = data.get('content', mood['content'])
        has_forbidden, forbidden_word = check_forbidden_words(new_content)
        if has_forbidden:
            return jsonify({
                'code': 400,
                'message': f'内容包含违禁词"{forbidden_word}"，请修改后重新提交',
                'data': None
            }), 400

        # 准备更新数据
        update_data = {
            'content': new_content,
            'updated_at': datetime.datetime.now()
        }

        if 'location' in data:
            update_data['location'] = data.get('location')

        if 'images' in data:
            update_data['images'] = json.dumps(data.get('images')) if data.get('images') else None

        db.update('mood', update_data, where='id = %s AND user_id = %s', where_params=(mood_id, user_id))

        return jsonify({
            'code': 0,
            'message': '更新成功',
            'data': update_data
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'更新失败: {str(e)}',
            'data': None
        }), 500


# 删除心情
@app.route('/deletemood/<int:mood_id>', methods=['DELETE'])
@token_required
def delete_mood(current_user, mood_id):
    try:
        user_id = current_user['id']

        # 检查心情是否存在
        mood = db.query_one('SELECT * FROM mood WHERE id = %s AND user_id = %s', (mood_id, user_id))
        if not mood:
            return jsonify({
                'code': 404,
                'message': '心情不存在',
                'data': None
            }), 404

        # 删除相关数据
        db.delete_one('mood_likes', where='mood_id = %s', where_params=(mood_id,))
        db.delete_one('mood_comments', where='mood_id = %s', where_params=(mood_id,))
        db.delete_one('mood', where='id = %s AND user_id = %s', where_params=(mood_id, user_id))

        return jsonify({
            'code': 0,
            'message': '删除成功',
            'data': None
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'删除失败: {str(e)}',
            'data': None
        }), 500


# 点赞/取消点赞
@app.route('/like/<int:mood_id>', methods=['POST'])
@token_required
def toggle_like(current_user, mood_id):
    try:
        user_id = current_user['id']

        # 检查心情是否存在
        mood = db.query_one('SELECT * FROM mood WHERE id = %s', (mood_id,))
        if not mood:
            return jsonify({
                'code': 404,
                'message': '心情不存在',
                'data': None
            }), 404

        # 检查是否已点赞
        existing_like = db.query_one(
            'SELECT * FROM mood_likes WHERE mood_id = %s AND user_id = %s',
            (mood_id, user_id)
        )

        if existing_like:
            # 取消点赞
            db.delete_one('mood_likes', where='mood_id = %s AND user_id = %s', where_params=(mood_id, user_id))

            # 更新mood表的likes字段
            db.execute('UPDATE mood SET likes = likes - 1 WHERE id = %s AND likes > 0', (mood_id,))

            action = 'unlike'
        else:
            # 点赞
            like_data = {
                'mood_id': mood_id,
                'user_id': user_id,
                'created_at': datetime.datetime.now()
            }
            db.insert('mood_likes', like_data)

            # 更新mood表的likes字段
            db.execute('UPDATE mood SET likes = likes + 1 WHERE id = %s', (mood_id,))

            action = 'like'

        # 获取更新后的点赞数
        updated_mood = db.query_one('SELECT likes FROM mood WHERE id = %s', (mood_id,))

        return jsonify({
            'code': 0,
            'message': f'{"取消" if action == "unlike" else ""}点赞成功',
            'data': {
                'mood_id': mood_id,
                'likes': updated_mood['likes'] if updated_mood else 0,
                'is_liked': action == 'like'
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'操作失败: {str(e)}',
            'data': None
        }), 500


# 添加评论
@app.route('/comment/<int:mood_id>', methods=['POST'])
@token_required
def add_comment(current_user, mood_id):
    try:
        user_id = current_user['id']

        # 检查心情是否存在
        mood = db.query_one('SELECT * FROM mood WHERE id = %s', (mood_id,))
        if not mood:
            return jsonify({
                'code': 404,
                'message': '心情不存在',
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

        # 检查违禁词
        has_forbidden, forbidden_word = check_forbidden_words(content)
        if has_forbidden:
            return jsonify({
                'code': 400,
                'message': f'内容包含违禁词"{forbidden_word}"，请修改后重新提交',
                'data': None
            }), 400

        # 添加评论
        comment_data = {
            'mood_id': mood_id,
            'user_id': user_id,
            'content': content,
            'created_at': datetime.datetime.now()
        }

        comment_id = db.insert('mood_comments', comment_data)
        comment_data['id'] = comment_id

        # 更新mood表的comments字段
        db.execute('UPDATE mood SET comments = comments + 1 WHERE id = %s', (mood_id,))

        # 获取用户信息
        user_query = 'SELECT username, avatar FROM users WHERE id = %s'
        user_info = db.query_one(user_query, (user_id,))

        if user_info:
            comment_data.update(user_info)

        return jsonify({
            'code': 0,
            'message': '评论成功',
            'data': comment_data
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'评论失败: {str(e)}',
            'data': None
        }), 500


# 获取评论列表
@app.route('/comments/<int:mood_id>', methods=['GET'])
@token_required
def get_comments(current_user, mood_id):
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('pageSize', 20, type=int)
        offset = (page - 1) * page_size

        query = '''
                SELECT mc.*, u.username, u.avatar
                FROM mood_comments mc
                         LEFT JOIN users u ON mc.user_id = u.id
                WHERE mc.mood_id = %s
                ORDER BY mc.created_at DESC
                    LIMIT %s
                OFFSET %s
                '''

        comments = db.query(query, (mood_id, page_size + 1, offset))

        has_more = len(comments) > page_size
        if has_more:
            comments = comments[:page_size]

        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'comments': comments,
                'has_more': has_more
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取评论失败: {str(e)}',
            'data': {'comments': [], 'has_more': False}
        }), 500


# 删除评论
@app.route('/comment/<int:comment_id>', methods=['DELETE'])
@token_required
def delete_comment(current_user, comment_id):
    try:
        user_id = current_user['id']

        # 检查评论是否存在
        comment = db.query_one('SELECT * FROM mood_comments WHERE id = %s AND user_id = %s', (comment_id, user_id))
        if not comment:
            return jsonify({
                'code': 404,
                'message': '评论不存在',
                'data': None
            }), 404

        mood_id = comment['mood_id']

        # 删除评论
        db.delete_one('mood_comments', where='id = %s AND user_id = %s', where_params=(comment_id, user_id))

        # 更新mood表的comments字段
        db.execute('UPDATE mood SET comments = comments - 1 WHERE id = %s AND comments > 0', (mood_id,))

        return jsonify({
            'code': 0,
            'message': '删除成功',
            'data': None
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'删除失败: {str(e)}',
            'data': None
        }), 500


# 上传单张图片
@app.route('/upload/image', methods=['POST'])
def upload_image():
    try:
        if 'image' not in request.files and 'images[]' not in request.files:
            return jsonify({
                'code': 400,
                'message': '没有选择图片',
                'data': None
            }), 400

        file = None
        if 'image' in request.files:
            file = request.files['image']
        elif 'images[]' in request.files:
            # 处理数组形式的文件上传
            files = request.files.getlist('images[]')
            if files and len(files) > 0:
                file = files[0]

        if not file or file.filename == '':
            return jsonify({
                'code': 400,
                'message': '没有选择图片',
                'data': None
            }), 400

        if not allowed_file(file.filename):
            return jsonify({
                'code': 400,
                'message': '文件类型不支持',
                'data': None
            }), 400

        image_url = save_image(file)

        if image_url:
            return jsonify({
                'code': 0,
                'message': '上传成功',
                'data': {
                    'url': image_url,
                    'filename': file.filename
                }
            })
        else:
            return jsonify({
                'code': 500,
                'message': '上传失败',
                'data': None
            }), 500
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'上传失败: {str(e)}',
            'data': None
        }), 500


# 批量上传图片
@app.route('/upload/images', methods=['POST'])
def upload_images():
    try:
        files = []

        # 尝试多种方式获取文件
        for key in request.files:
            if 'images' in key or 'image' in key:
                file_list = request.files.getlist(key)
                files.extend(file_list)

        if not files:
            return jsonify({
                'code': 400,
                'message': '没有选择图片',
                'data': None
            }), 400

        urls = []

        for file in files:
            if file and file.filename and allowed_file(file.filename):
                image_url = save_image(file)
                if image_url:
                    urls.append(image_url)

        return jsonify({
            'code': 0,
            'message': f'成功上传{len(urls)}张图片',
            'data': {
                'urls': urls,
                'count': len(urls)
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'上传失败: {str(e)}',
            'data': {'urls': [], 'count': 0}
        }), 500


# 获取当前位置
@app.route('/location', methods=['GET'])
def get_location():
    try:
        # 这里可以集成第三方地图API，如百度地图、高德地图
        # 这里简单返回一个模拟数据
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'address': '北京市海淀区',
                'latitude': 39.9042,
                'longitude': 116.4074
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取位置失败: {str(e)}',
            'data': None
        }), 500