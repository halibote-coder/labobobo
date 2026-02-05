from flask import Blueprint, render_template, redirect, url_for, session
from core.config import BaseMySql

app = Blueprint('admin', __name__, url_prefix='/admin')
db = BaseMySql()


@app.route('/')
def index():
    """首页"""
    return redirect(url_for('admin.dashboard'))


@app.route('/dashboard')
def dashboard():
    """后台管理仪表盘"""
    return render_template('/admin/dashboard.html', title='后台管理')


@app.route('/tasks')
def tasks():
    """任务管理页面"""
    return render_template('/admin/tasks.html', title='任务管理')


@app.route('/moods')
def moods():
    """心情管理页面"""
    return render_template('/admin/moods.html', title='心情管理')


@app.route('/users')
def users():
    """用户管理页面"""
    return render_template('/admin/users.html', title='用户管理')
