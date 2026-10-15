"""Student-only authentication. Admin signup/access is intentionally disabled."""
from __future__ import annotations
from datetime import datetime, timezone
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from database.db import execute, fetch_one
from utils.security import audit, csrf_protect, valid_email, new_csrf, rate_limited, record_failure, clear_failures

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET','POST'])
@csrf_protect
def register():
    if session.get('user_db_id'):
        return redirect(url_for('main.dashboard'))
    if request.method == 'POST':
        user_id = request.form.get('user_id','').strip()
        name = request.form.get('name','').strip()
        email = request.form.get('email','').strip().lower()
        password = request.form.get('password','')
        if len(name) < 2 or len(user_id) < 3 or not valid_email(email) or len(password) < 8:
            flash('Use a valid name, user ID, email and password of at least 8 characters.', 'error')
            return render_template('register.html')
        if fetch_one('SELECT id FROM users WHERE user_id=? OR email=?', (user_id,email)):
            flash('User ID or email already exists.', 'error')
            return render_template('register.html')
        uid = execute('INSERT INTO users(user_id,name,email,password_hash,role) VALUES(?,?,?,?,?)', (user_id,name,email,generate_password_hash(password, method='scrypt'),'student'))
        execute('INSERT INTO profiles(user_id) VALUES(?)', (uid,))
        audit(uid,'account_created')
        flash('Account created successfully. Please sign in.', 'success')
        return redirect(url_for('auth.login'))
    return render_template('register.html')

@auth_bp.route('/login', methods=['GET','POST'])
@csrf_protect
def login():
    if session.get('user_db_id'):
        return redirect(url_for('main.dashboard'))
    if request.method == 'POST':
        identifier = request.form.get('identifier','').strip()
        password = request.form.get('password','')
        throttle = f"{request.remote_addr}:{identifier.lower()}"
        if rate_limited(throttle):
            flash('Too many failed attempts. Please wait 10 minutes and try again.', 'error')
            return render_template('login.html')
        user = fetch_one('SELECT * FROM users WHERE (user_id=? OR email=?) AND role="student"', (identifier,identifier.lower()))
        if not user or not check_password_hash(user['password_hash'], password):
            record_failure(throttle)
            audit(None,'login_failed',{'identifier_type':'email' if '@' in identifier else 'user_id'})
            flash('Invalid User ID/email or password.', 'error')
            return render_template('login.html')
        clear_failures(throttle); session.clear(); new_csrf()
        session['user_db_id']=user['id']; session['user_id']=user['user_id']; session['name']=user['name']; session['role']='student'
        execute('UPDATE users SET last_login_at=? WHERE id=?', (datetime.now(timezone.utc).isoformat(),user['id']))
        audit(user['id'],'login_success')
        return redirect(url_for('main.dashboard'))
    return render_template('login.html')

@auth_bp.route('/logout', methods=['POST'])
@csrf_protect
def logout():
    uid=session.get('user_db_id'); audit(uid,'logout')
    session.clear(); flash('You have been logged out.','success')
    return redirect(url_for('auth.login'))
