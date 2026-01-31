from http.cookiejar import debug

from flask import Blueprint, render_template

from core.config import BaseMySql

app = Blueprint('admin', __name__, url_prefix='/admin')
db = BaseMySql()


@app.route('/')
def index():
    """首页"""

    return render_template('/admin/index.html', title='首页')
