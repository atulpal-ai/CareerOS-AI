"""JSON APIs for product integrations and lightweight AI coaching."""
from __future__ import annotations
import json
from flask import Blueprint, jsonify, request, session
from .main import login_required, calculate_readiness
from database.db import fetch_one, fetch_all, execute
from services.ai_service import coach_response
from utils.security import csrf_protect, audit

api_bp=Blueprint('api',__name__,url_prefix='/api')

@api_bp.get('/me')
@login_required
def me():
    uid=session['user_db_id']; user=fetch_one('SELECT id,user_id,name,email,role,created_at FROM users WHERE id=?',(uid,)); profile=fetch_one('SELECT * FROM profiles WHERE user_id=?',(uid,));
    return jsonify({'user':dict(user),'profile':dict(profile) if profile else None})

@api_bp.post('/coach')
@login_required
@csrf_protect
def coach():
    uid=session['user_db_id']; question=request.form.get('question','').strip()
    if not question or len(question)>2000: return jsonify(error='Question must be 1-2000 characters.'),400
    profile=fetch_one('SELECT * FROM profiles WHERE user_id=?',(uid,)); r=fetch_one('SELECT result_json FROM resume_analyses WHERE user_id=? ORDER BY id DESC LIMIT 1',(uid,)); p=fetch_one('SELECT result_json FROM placement_predictions WHERE user_id=?',(uid,))
    resume=json.loads(r['result_json']) if r else None; pred=json.loads(p['result_json']) if p else None
    answer,source=coach_response(question,dict(profile) if profile else {},resume,pred)
    audit(uid,'ai_coach_query',{'source':source})
    return jsonify(answer=answer,source=source)


@api_bp.post('/roadmap/toggle')
@login_required
@csrf_protect
def roadmap_toggle():
    uid=session['user_db_id']; key=request.form.get('task_key','').strip(); completed=1 if request.form.get('completed')=='1' else 0
    if not key or len(key)>120: return jsonify(error='Invalid task key'),400
    execute('INSERT INTO roadmap_progress(user_id,task_key,completed) VALUES(?,?,?) ON CONFLICT(user_id,task_key) DO UPDATE SET completed=excluded.completed,updated_at=CURRENT_TIMESTAMP',(uid,key,completed))
    audit(uid,'roadmap_progress',{'task_key':key,'completed':completed})
    return jsonify(ok=True)
