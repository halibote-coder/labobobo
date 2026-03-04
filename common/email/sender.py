#!/usr/bin/env python3
# 邮件发送工具

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import Header
import os
import configparser

class EmailSender:
    """邮件发送类"""
    
    def __init__(self):
        """初始化邮件发送器"""
        # 从环境变量或配置文件读取邮件配置
        self.smtp_server = os.environ.get('SMTP_SERVER', 'smtp.qq.com')
        self.smtp_port = int(os.environ.get('SMTP_PORT', 587))
        self.smtp_username = os.environ.get('SMTP_USERNAME', '1472246375@qq.com')
        self.smtp_password = os.environ.get('SMTP_PASSWORD', 'bipdsctxzzkdiaaa')
        self.sender_email = os.environ.get('SENDER_EMAIL', '1472246375@qq.com')
    
    def send_reset_password_email(self, to_email, reset_token):
        """发送密码重置邮件"""
        try:
            # 构建邮件内容
            subject = '密码重置请求'
            reset_link = f'http://127.0.0.1:5000/auth/reset_password?token={reset_token}'
            
            html_content = f"""
            <html>
            <body>
                <h2>密码重置请求</h2>
                <p>您收到这封邮件是因为有人请求重置您的账户密码。</p>
                <p>请点击以下链接重置您的密码：</p>
                <p><a href="{reset_link}">重置密码</a></p>
                <p>如果您没有请求重置密码，请忽略此邮件。</p>
                <p>此链接将在24小时后失效。</p>
                <br>
                <p>--</p>
                <p>四象限任务管理系统</p>
            </body>
            </html>
            """
            
            return self._send_email(to_email, subject, html_content)
        except Exception as e:
            print(f"发送密码重置邮件失败: {e}")
            return False
    
    def send_verification_email(self, to_email, verification_token):
        """发送邮箱验证邮件"""
        try:
            # 构建邮件内容
            subject = '邮箱验证'
            verification_link = f'http://127.0.0.1:5000/auth/verify_email?token={verification_token}'
            
            html_content = f"""
            <html>
            <body>
                <h2>邮箱验证</h2>
                <p>感谢您注册四象限任务管理系统！</p>
                <p>请点击以下链接验证您的邮箱地址：</p>
                <p><a href="{verification_link}">验证邮箱</a></p>
                <p>如果您没有注册此账户，请忽略此邮件。</p>
                <p>此链接将在24小时后失效。</p>
                <br>
                <p>--</p>
                <p>四象限任务管理系统</p>
            </body>
            </html>
            """
            
            return self._send_email(to_email, subject, html_content)
        except Exception as e:
            print(f"发送邮箱验证邮件失败: {e}")
            return False
    
    def _send_email(self, to_email, subject, html_content):
        """发送邮件的核心方法"""
        try:
            # 创建邮件
            msg = MIMEMultipart('alternative')
            msg['From'] = Header('四象限任务管理系统', 'utf-8')
            msg['To'] = to_email
            msg['Subject'] = Header(subject, 'utf-8')
            
            # 添加HTML内容
            part = MIMEText(html_content, 'html', 'utf-8')
            msg.attach(part)
            
            # 连接SMTP服务器并发送邮件
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_username, self.smtp_password)
                server.send_message(msg)
            
            print(f"邮件发送成功: {to_email}")
            return True
        except Exception as e:
            print(f"发送邮件失败: {e}")
            return False

# 创建全局邮件发送器实例
email_sender = EmailSender()
