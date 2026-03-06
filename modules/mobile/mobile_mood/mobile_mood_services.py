"""
移动端动态模块业务逻辑服务
"""
import datetime
import os
import uuid
import re
import json
from werkzeug.utils import secure_filename
from config.database import BaseMySql
from modules.mobile.mobile_mood.mobile_mood_models import MobileMoodModel


class MobileMoodService:
    """移动端动态业务逻辑服务"""

    def __init__(self):
        self.mobile_mood_model = MobileMoodModel()
        self.db = BaseMySql()

    def format_response(self, data=None, message='success', has_more=False):
        """格式化响应"""
        return {
            'code': 0,
            'message': message,
            'data': data,
            'has_more': has_more
        }

    def format_error(self, code, message):
        """格式化错误响应"""
        return {
            'code': code,
            'message': message,
            'data': None
        }

    def get_moods(self, page, page_size, user_id=None, current_user_id=None):
        """获取动态列表"""
        offset = (page - 1) * page_size

        if user_id:
            moods = self.mobile_mood_model.get_user_moods(user_id, page_size, offset)
            total = self.mobile_mood_model.get_user_moods_count(user_id)
        else:
            moods = self.mobile_mood_model.get_moods(page_size, offset)
            total = self.mobile_mood_model.get_moods_count()

        for mood in moods:
            likes_count = self.mobile_mood_model.get_likes_count(mood['id'])
            mood['likes_count'] = likes_count
            comments_count = self.mobile_mood_model.get_comments_count(mood['id'])
            mood['comments_count'] = comments_count

            if current_user_id:
                like = self.mobile_mood_model.check_like(mood['id'], current_user_id)
                mood['is_liked'] = bool(like)
            else:
                mood['is_liked'] = False

            if mood.get('created_at'):
                if hasattr(mood['created_at'], 'strftime'):
                    mood['created_at'] = mood['created_at'].strftime('%Y-%m-%d %H:%M:%S')

            # 将 images 字符串解析为数组
            if mood.get('images'):
                try:
                    mood['images'] = json.loads(mood['images'])
                except (json.JSONDecodeError, TypeError):
                    mood['images'] = []
            else:
                mood['images'] = []

        has_more = len(moods) == page_size and (page * page_size) < total

        return self.format_response(data={
            'moods': moods,
            'has_more': has_more,
            'total': total
        })

    def get_mood(self, mood_id, user_id=None):
        """获取动态详情"""
        mood = self.mobile_mood_model.get_mood(mood_id)

        if not mood:
            return self.format_error(404, '动态不存在')

        likes_count = self.mobile_mood_model.get_likes_count(mood_id)
        mood['likes_count'] = likes_count
        comments_count = self.mobile_mood_model.get_comments_count(mood_id)
        mood['comments_count'] = comments_count

        if user_id:
            like = self.mobile_mood_model.check_like(mood_id, user_id)
            mood['is_liked'] = bool(like)
        else:
            mood['is_liked'] = False

        if mood.get('created_at'):
            if hasattr(mood['created_at'], 'strftime'):
                mood['created_at'] = mood['created_at'].strftime('%Y-%m-%d %H:%M:%S')

        # 将 images 字符串解析为数组
        if mood.get('images'):
            try:
                mood['images'] = json.loads(mood['images'])
            except (json.JSONDecodeError, TypeError):
                mood['images'] = []
        else:
            mood['images'] = []

        return self.format_response(data=mood)

    def create_mood(self, user_id, content, location=None, visibility='public', images=None, image_url=None):
        """创建动态"""
        if not content and not image_url and not images:
            return self.format_error(400, '内容和图片不能同时为空')

        mood_data = {
            'user_id': user_id,
            'content': content,
            'location': location,
            'visibility': visibility,
            'created_at': datetime.datetime.now(),
            'updated_at': datetime.datetime.now()
        }

        if images:
            mood_data['images'] = images if isinstance(images, str) else json.dumps(images)

        if image_url:
            mood_data['images'] = image_url

        mood_id = self.mobile_mood_model.create_mood(mood_data)

        # 获取完整的动态数据返回给前端
        mood = self.mobile_mood_model.get_mood(mood_id)
        if mood:
            likes_count = self.mobile_mood_model.get_likes_count(mood_id)
            mood['likes_count'] = likes_count
            mood['is_liked'] = False

            if mood.get('created_at'):
                if hasattr(mood['created_at'], 'strftime'):
                    mood['created_at'] = mood['created_at'].strftime('%Y-%m-%d %H:%M:%S')

            # 将 images 字符串解析为数组
            if mood.get('images'):
                try:
                    mood['images'] = json.loads(mood['images'])
                except (json.JSONDecodeError, TypeError):
                    mood['images'] = []
            else:
                mood['images'] = []

        return self.format_response(data=mood, message='发布成功')

    def update_mood(self, user_id, mood_id, content, location=None, visibility=None):
        """更新动态"""
        mood = self.mobile_mood_model.get_mood(mood_id)
        if not mood:
            return self.format_error(404, '动态不存在')

        if mood['user_id'] != user_id:
            return self.format_error(403, '无权修改此动态')

        update_data = {
            'content': content,
            'updated_at': datetime.date.today()
        }

        if location is not None:
            update_data['location'] = location

        if visibility is not None:
            update_data['visibility'] = visibility

        self.mobile_mood_model.update_mood(mood_id, user_id, update_data)
        return self.format_response(message='更新成功')

    def delete_mood(self, user_id, mood_id):
        """删除动态"""
        mood = self.mobile_mood_model.get_mood(mood_id)
        if not mood:
            return self.format_error(404, '动态不存在')

        if mood['user_id'] != user_id:
            return self.format_error(403, '无权删除此动态')

        self.mobile_mood_model.delete_mood(mood_id, user_id)
        return self.format_response(message='删除成功')

    def like_mood(self, user_id, mood_id):
        """点赞动态"""
        mood = self.mobile_mood_model.get_mood(mood_id)
        if not mood:
            return self.format_error(404, '动态不存在')

        existing_like = self.mobile_mood_model.check_like(mood_id, user_id)
        if existing_like:
            return self.format_error(400, '已经点赞过了')

        self.mobile_mood_model.like_mood(mood_id, user_id)
        
        if mood.get('user_id') != user_id:
            sender = self.db.select_one('users', fields=['username'], where='id = %s', where_params=(user_id,))
            sender_name = sender.get('username', '用户') if sender else '用户'
            message_data = {
                'sender_id': user_id,
                'receiver_id': mood['user_id'],
                'subject': '点赞通知',
                'content': f'{sender_name}点赞了你的动态',
                'is_read': 0,
                'is_deleted_by_sender': 0,
                'is_deleted_by_receiver': 0,
                'created_at': datetime.datetime.now()
            }
            self.db.insert('messages', message_data)
        
        return self.format_response(message='点赞成功')

    def unlike_mood(self, user_id, mood_id):
        """取消点赞"""
        existing_like = self.mobile_mood_model.check_like(mood_id, user_id)
        if not existing_like:
            return self.format_error(400, '还没有点赞')

        self.mobile_mood_model.unlike_mood(mood_id, user_id)
        return self.format_response(message='取消点赞成功')

    def get_comments(self, mood_id, page=1, page_size=10, user_id=None):
        """获取评论列表"""
        offset = (page - 1) * page_size
        comments = self.mobile_mood_model.get_comments(mood_id, page_size, offset)
        total = self.mobile_mood_model.get_comments_count(mood_id)

        for comment in comments:
            if comment.get('created_at'):
                if hasattr(comment['created_at'], 'strftime'):
                    comment['created_at'] = comment['created_at'].strftime('%Y-%m-%d %H:%M:%S')
            
            if user_id:
                comment['is_liked'] = bool(self.mobile_mood_model.check_comment_like(comment['id'], user_id))
            else:
                comment['is_liked'] = False
            
            comment['likes'] = self.mobile_mood_model.get_comment_likes_count(comment['id'])

        has_more = len(comments) == page_size and (page * page_size) < total

        return self.format_response(data={
            'comments': comments,
            'comments_count': total,
            'has_more': has_more,
            'total': total
        })

    def add_comment(self, user_id, mood_id, content, reply_to=None):
        """添加评论"""
        if not content or not content.strip():
            return self.format_error(400, '评论内容不能为空')

        mood = self.mobile_mood_model.get_mood(mood_id)
        if not mood:
            return self.format_error(404, '动态不存在')

        comment_data = {
            'mood_id': mood_id,
            'user_id': user_id,
            'content': content.strip(),
            'created_at': datetime.datetime.now()
        }
        if reply_to is not None:
            comment_data['reply_to'] = reply_to

        comment_id = self.mobile_mood_model.add_comment(comment_data)
        self.mobile_mood_model.increment_comments(mood_id)

        comment = self.db.select_join_one(
            table='mood_comments mc',
            joins=[{'table': 'users u', 'on': 'mc.user_id = u.id', 'type': 'LEFT'}],
            fields='mc.*, u.username, u.avatar, u.is_verified, u.member_level',
            where='mc.id = %s',
            where_params=(comment_id,)
        )

        if comment and comment.get('created_at'):
            if hasattr(comment['created_at'], 'strftime'):
                comment['created_at'] = comment['created_at'].strftime('%Y-%m-%d %H:%M:%S')

        if mood.get('user_id') != user_id:
            sender_name = comment.get('username', '用户') if comment else '用户'
            message_data = {
                'sender_id': user_id,
                'receiver_id': mood['user_id'],
                'subject': '评论通知',
                'content': f'{sender_name}评论了你的动态：{content.strip()[:50]}{"..." if len(content.strip()) > 50 else ""}',
                'is_read': 0,
                'is_deleted_by_sender': 0,
                'is_deleted_by_receiver': 0,
                'created_at': datetime.datetime.now()
            }
            self.db.insert('messages', message_data)

        return self.format_response(data=comment, message='评论成功')

    def delete_comment(self, comment_id, user_id):
        """删除评论"""
        comment = self.db.select_one('mood_comments', where='id = %s', where_params=(comment_id,))
        if not comment:
            return self.format_error(404, '评论不存在')

        if comment['user_id'] != user_id:
            return self.format_error(403, '无权删除此评论')

        self.mobile_mood_model.delete_comment(comment_id, user_id)
        self.mobile_mood_model.decrement_comments(comment['mood_id'])

        return self.format_response(message='删除成功')

    def like_comment(self, user_id, comment_id):
        """点赞评论"""
        comment = self.db.select_one('mood_comments', where='id = %s', where_params=(comment_id,))
        if not comment:
            return self.format_error(404, '评论不存在')

        existing_like = self.mobile_mood_model.check_comment_like(comment_id, user_id)
        if existing_like:
            return self.format_error(400, '已经点赞过了')

        self.mobile_mood_model.like_comment(comment_id, user_id)
        return self.format_response(message='点赞成功')

    def report_mood(self, user_id, mood_id, reason, description=''):
        """举报动态"""
        mood = self.mobile_mood_model.get_mood(mood_id)
        if not mood:
            return self.format_error(404, '动态不存在')

        report_data = {
            'user_id': user_id,
            'mood_id': mood_id,
            'reason': reason,
            'description': description,
            'status': 'pending',
            'created_at': datetime.datetime.now()
        }

        self.db.insert('mood_reports', report_data)
        return self.format_response(message='举报成功')

    def increment_views(self, mood_id):
        """增加浏览数"""
        self.mobile_mood_model.increment_views(mood_id)
        return self.format_response(message='浏览数增加成功')
