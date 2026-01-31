import datetime
import os
from functools import wraps

import jwt
from flask import Blueprint, request, jsonify, render_template, redirect, url_for
from flask_bcrypt import Bcrypt

from core.config import BaseMySql

app = Blueprint('auth', __name__, url_prefix='/auth')
bcrypt = Bcrypt()
db = BaseMySql()


def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        if 'Authorization' in request.headers:
            token = request.headers['Authorization'].split(" ")[1]

        if not token:
            return redirect(url_for('auth.signup'))

        try:
            jwt_secret_key = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key'
            data = jwt.decode(token, jwt_secret_key, algorithms=["HS256"])
            current_user = db.query_one('SELECT * FROM users WHERE id = %s', (data['user_id'],))
        except:
            return jsonify({'message': 'Token is invalid!'}), 401

        return f(current_user, *args, **kwargs)

    return decorated


@app.route('/signup')
def signup():
    return render_template('signup.html')


@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()

    if not data or not data.get('username') or not data.get('email') or not data.get('password'):
        return jsonify({'message': 'Missing required fields!'}), 400

    username_exists = db.count('users', 'username = %s', (data['username'],))
    if username_exists:
        return jsonify({'message': 'Username already exists!'}), 400

    useremail_exists = db.count('users', 'email = %s', (data['email'],))
    if useremail_exists:
        return jsonify({'message': 'Email already exists!'}), 400

    hashed_password = bcrypt.generate_password_hash(data['password']).decode('utf-8')

    user = {
        'username': data['username'],
        'email': data['email'],
        'password_hash': hashed_password
    }

    user_id = db.insert('users', user)
    if not user_id:
        return jsonify({'message': 'Failed to create user!'}), 500

    return jsonify({'message': 'User created successfully!'}), 201


@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()

    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'message': 'Missing credentials!'}), 400
    username = data['username']
    user = db.query_one('SELECT * FROM users WHERE username = %s', (username))

    if not user or not bcrypt.check_password_hash(user['password_hash'], data['password']):
        return jsonify({'message': 'Invalid credentials!'}), 401

    jwt_secret_key = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key'
    token = jwt.encode({
        'user_id': user['id'],
        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
    }, jwt_secret_key)

    return jsonify({
        'token': token,
        'user': {
            'id': user['id'],
            'username': user['username'],
            'email': user['email']
        }
    }), 200
