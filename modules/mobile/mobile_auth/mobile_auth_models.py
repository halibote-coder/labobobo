"""
移动端认证模块数据模型
"""
from config.database import BaseMySql


class MobileAuthModel:
    """移动端认证数据模型"""

    def __init__(self):
        self.db = BaseMySql()

    def get_by_username(self, username):
        """根据用户名获取用户"""
        return self.db.select_one('users', where='username = %s', where_params=(username,))

    def get_by_email(self, email):
        """根据邮箱获取用户"""
        return self.db.select_one('users', where='email = %s', where_params=(email,))

    def get_by_openid(self, openid):
        """根据微信openid获取用户"""
        return self.db.select_one('users', where='wechat_openid = %s', where_params=(openid,))

    def create_user(self, user_data):
        """创建用户"""
        return self.db.insert('users', user_data)

    def get_by_id(self, user_id):
        """根据ID获取用户"""
        return self.db.select_one('users', where='id = %s', where_params=(user_id,))

    def save_reset_token(self, user_id, token, expiry):
        """保存重置密码Token"""
        reset_data = {
            'user_id': user_id,
            'token': token,
            'expiry': expiry
        }
        return self.db.insert('password_reset_tokens', reset_data)

    def get_reset_token(self, token):
        """获取重置密码Token"""
        return self.db.select_one('password_reset_tokens', where='token = %s', where_params=(token,))

    def delete_reset_token(self, token):
        """删除重置密码Token"""
        return self.db.delete_one('password_reset_tokens', where='token = %s', where_params=(token,))

    def update_password(self, user_id, hashed_password):
        """更新密码"""
        return self.db.update('users', {'password_hash': hashed_password}, where='id = %s', where_params=(user_id,))

    def save_verification_token(self, user_id, token, expiry):
        """保存验证邮箱Token"""
        verification_data = {
            'user_id': user_id,
            'token': token,
            'expiry': expiry
        }
        return self.db.insert('email_verification_tokens', verification_data)

    def get_verification_token(self, token):
        """获取验证邮箱Token"""
        return self.db.select_one('email_verification_tokens', where='token = %s', where_params=(token,))

    def delete_verification_token(self, token):
        """删除验证邮箱Token"""
        return self.db.delete_one('email_verification_tokens', where='token = %s', where_params=(token,))

    def update_email_verified(self, user_id):
        """更新邮箱验证状态"""
        return self.db.update('users', {'email_verified': 1}, where='id = %s', where_params=(user_id,))
