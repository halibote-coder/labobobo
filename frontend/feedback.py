from flask import Blueprint, request, jsonify, render_template
from core.config import BaseMySql
from frontend.auth import token_required

app = Blueprint('feedback', __name__, url_prefix='/feedback')
db = BaseMySql()


@app.route('/index')
def index():
    """意见反馈首页"""
    return render_template('feedback.html')


# 获取反馈列表
@app.route('/list', methods=['GET'])
@token_required
def get_feedback_list(current_user):
    """获取用户的反馈列表"""
    try:
        user_id = current_user['id']
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        offset = (page - 1) * per_page

        # 获取用户的反馈列表
        feedback_list = db.select('feedback', 
                                where='user_id = %s', 
                                where_params=(user_id,),
                                order_by='created_at DESC',
                                limit=per_page,
                                offset=offset)

        # 获取总数
        total = db.count('feedback', where='user_id = %s', where_params=(user_id,))
        has_more = offset + len(feedback_list) < total

        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'feedback_list': feedback_list,
                'has_more': has_more
            }
        })
    except Exception as e:
        print(f"获取反馈列表异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


# 创建反馈
@app.route('/create', methods=['POST'])
@token_required
def create_feedback(current_user):
    """创建新的意见反馈"""
    try:
        user_id = current_user['id']
        data = request.get_json()

        if not data or not data.get('content') or not data.get('type'):
            return jsonify({'code': 400, 'message': '缺少必要字段'}), 400

        # 确保反馈表存在
        try:
            # 检查表是否存在
            table_exists = db.table_exists('feedback')
            if not table_exists:
                # 创建反馈表
                feedback_table = {
                    'id': 'INT AUTO_INCREMENT',
                    'user_id': 'INT',
                    'content': 'TEXT NOT NULL',
                    'type': 'VARCHAR(50) NOT NULL',
                    'status': "VARCHAR(50) DEFAULT 'pending'",
                    'created_at': 'TIMESTAMP DEFAULT CURRENT_TIMESTAMP',
                    'updated_at': 'TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP'
                }
                db.create_table('feedback', feedback_table, primary_key='id')
                # 尝试添加外键约束（如果users表存在）
                try:
                    db.execute('ALTER TABLE feedback ADD CONSTRAINT fk_feedback_user FOREIGN KEY (user_id) REFERENCES users(id)')
                except:
                    pass
        except Exception as e:
            print(f'检查/创建反馈表错误: {e}')

        # 准备要插入的数据字典
        feedback_data = {
            'user_id': user_id,
            'content': data['content'],
            'type': data['type'],
            'status': 'pending'
        }

        # 插入数据并获取新记录的 ID
        feedback_id = db.insert('feedback', feedback_data)
        feedback_data['id'] = feedback_id

        return jsonify({
            'code': 0,
            'message': 'success',
            'data': feedback_data
        })
    except Exception as e:
        print(f"创建反馈异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'创建失败: {str(e)}'}), 500
