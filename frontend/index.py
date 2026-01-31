from http.cookiejar import debug

from flask import Blueprint, render_template, request, flash, redirect, url_for

from core.config import BaseMySql

app = Blueprint('index', __name__)
db = BaseMySql()


@app.route('/')
def index():
    """首页"""

    return render_template('index.html', title='首页')


@app.route('/about')
def about():
    """关于页面"""
    return render_template('about.html', title='关于我们')


@app.route('/contact', methods=['GET', 'POST'])
def contact():
    """联系页面"""
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        message = request.form.get('message')

        flash(f'谢谢 {name}！我们已经收到你的消息。', 'success')
        return redirect(url_for('index.contact'))

    return render_template('contact.html', title='联系我们')
