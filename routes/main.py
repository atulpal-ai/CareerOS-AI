"""Landing, dashboard, profile and settings routes."""
from __future__ import annotations
import json
from functools import wraps
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from database.db import fetch_one, fetch_all, execute
from utils.security import csrf_protect, audit
from utils.scoring import score_of, normalize_resume

main_bp=Blueprint('main',__name__)

def login_required(fn):
    @wraps(fn)
    def wrapper(*args,**kwargs):
        if not session.get('user_db_id'):
            flash('Please sign in to continue.','error'); return redirect(url_for('auth.login'))
        return fn(*args,**kwargs)
    return wrapper

@main_bp.route('/')
def home():
    return redirect(url_for('main.dashboard')) if session.get('user_db_id') else render_template('home.html')

@main_bp.route('/dashboard')
@login_required
def dashboard():
    uid=session['user_db_id']
    user=fetch_one('SELECT * FROM users WHERE id=?',(uid,))
    profile=fetch_one('SELECT * FROM profiles WHERE user_id=?',(uid,))
    r=fetch_one('SELECT result_json,created_at FROM resume_analyses WHERE user_id=? ORDER BY id DESC LIMIT 1',(uid,))
    p=fetch_one('SELECT result_json,created_at FROM placement_predictions WHERE user_id=?',(uid,))
    resume=normalize_resume(json.loads(r['result_json'])) if r else None; prediction=json.loads(p['result_json']) if p else None
    tasks=build_tasks(resume,prediction,profile)
    readiness=calculate_readiness(resume,prediction,profile)
    history=[dict(x) for x in fetch_all('SELECT score,source,created_at FROM readiness_snapshots WHERE user_id=? ORDER BY id DESC LIMIT 7',(uid,))]
    return render_template('dashboard.html',user=user,profile=profile,resume=resume,prediction=prediction,tasks=tasks,readiness=readiness,history=list(reversed(history)))

READINESS_WEIGHTS={'Resume quality':0.35,'Placement model':0.35,'Academic profile':0.30}

def load_resume(uid):
    r=fetch_one('SELECT result_json FROM resume_analyses WHERE user_id=? ORDER BY id DESC LIMIT 1',(uid,))
    return normalize_resume(json.loads(r['result_json'])) if r else None

def readiness_components(resume,prediction,profile):
    """Weighted, explainable readiness: resume 35% + ML placement probability 35% + academics 30% (renormalised over what exists)."""
    comp={}
    if resume: comp['Resume quality']=score_of(resume)
    if prediction: comp['Placement model']=float(prediction.get('probability',0))
    if profile:
        parts=[]
        if profile['cgpa'] is not None: parts.append(min(100,max(0,float(profile['cgpa'])/10*100)))
        if profile['aptitude_score'] is not None: parts.append(min(100,max(0,float(profile['aptitude_score']))))
        if profile['soft_skills'] is not None: parts.append(min(100,max(0,float(profile['soft_skills'])/5*100)))
        if parts: comp['Academic profile']=sum(parts)/len(parts)
    return {k:round(v,1) for k,v in comp.items()}

def calculate_readiness(resume,prediction,profile):
    comp=readiness_components(resume,prediction,profile)
    if not comp: return 0.0
    w=sum(READINESS_WEIGHTS[k] for k in comp)
    return round(sum(v*READINESS_WEIGHTS[k] for k,v in comp.items())/w,1)

def build_tasks(resume,prediction,profile):
    tasks=[]
    if not resume: tasks.append({'key':'resume','title':'Analyze your resume against a target role','link':'resume.analyzer'})
    if resume and resume.get('skill_match',{}).get('missing_skills'): tasks.append({'key':'skills','title':'Close your highest-priority skill gaps','link':'resume.skill_gap'})
    if not prediction: tasks.append({'key':'prediction','title':'Run your placement readiness prediction','link':'placement.placement'})
    if resume: tasks.append({'key':'roadmap','title':'Follow the personalized learning roadmap','link':'resume.roadmap'})
    return tasks[:4]

@main_bp.route('/profile',methods=['GET','POST'])
@login_required
@csrf_protect
def profile():
    uid=session['user_db_id']
    if request.method=='POST':
        try:
            name=request.form.get('name','').strip(); email=request.form.get('email','').strip().lower()
            if len(name)<2: raise ValueError('Name is required.')
            existing=fetch_one('SELECT id FROM users WHERE email=? AND id<>?',(email,uid))
            if existing: raise ValueError('That email is already in use.')
            vals=(float(request.form['cgpa']) if request.form.get('cgpa') else None,int(request.form.get('internships',0)),int(request.form.get('projects',0)),int(request.form.get('certifications',0)),int(request.form.get('aptitude_score',0)),float(request.form.get('soft_skills',0)),request.form.get('extracurricular','No'),request.form.get('placement_training','No'),float(request.form.get('ssc_marks',0)),float(request.form.get('hsc_marks',0)),request.form.get('target_role','').strip() or None,uid)
            if vals[0] is not None and not 0<=vals[0]<=10: raise ValueError('CGPA must be between 0 and 10.')
            if not 0<=vals[5]<=5: raise ValueError('Soft skills must be between 0 and 5.')
            if not 0<=vals[4]<=100: raise ValueError('Aptitude score must be between 0 and 100.')
            execute('UPDATE users SET name=?,email=? WHERE id=?',(name,email,uid))
            execute('''UPDATE profiles SET cgpa=?,internships=?,projects=?,certifications=?,aptitude_score=?,soft_skills=?,extracurricular=?,placement_training=?,ssc_marks=?,hsc_marks=?,target_role=?,updated_at=CURRENT_TIMESTAMP WHERE user_id=?''',vals)
            session['name']=name; audit(uid,'profile_updated'); flash('Profile updated successfully.','success')
        except (ValueError,KeyError) as exc: flash(str(exc),'error')
        return redirect(url_for('main.profile'))
    return render_template('profile.html',user=fetch_one('SELECT * FROM users WHERE id=?',(uid,)),profile=fetch_one('SELECT * FROM profiles WHERE user_id=?',(uid,)))

@main_bp.route('/settings')
@login_required
def settings(): return render_template('settings.html')
