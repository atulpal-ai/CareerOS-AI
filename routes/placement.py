"""Placement prediction, what-if simulator and consolidated report."""
from __future__ import annotations
import json
from datetime import datetime
from flask import Blueprint, flash, render_template, request, session
from database.db import execute, fetch_one
from .main import login_required, load_resume, readiness_components, calculate_readiness
from services.ml_service import prediction_service
from services.roadmap_engine import roadmap_from_resume
from utils.security import csrf_protect, audit

placement_bp=Blueprint('placement',__name__)

def _latest_prediction(uid):
    row=fetch_one('SELECT result_json,created_at FROM placement_predictions WHERE user_id=?',(uid,))
    if not row: return None
    result=json.loads(row['result_json']); result['created_at']=row['created_at']; return result

@placement_bp.route('/placement',methods=['GET','POST'])
@login_required
@csrf_protect
def placement():
    uid=session['user_db_id']; result=_latest_prediction(uid)
    if request.method=='POST':
        try:
            profile=fetch_one('SELECT * FROM profiles WHERE user_id=?',(uid,))
            if not profile or profile['cgpa'] is None: raise ValueError('Complete your academic profile before running a prediction.')
            result=prediction_service.predict_from_profile(dict(profile))
            execute('''INSERT INTO placement_predictions(user_id,result_json) VALUES(?,?) ON CONFLICT(user_id) DO UPDATE SET result_json=excluded.result_json,created_at=CURRENT_TIMESTAMP''',(uid,json.dumps(result,default=str)))
            audit(uid,'placement_prediction',{'probability':result.get('probability'),'prediction':result.get('prediction')})
            try: execute('INSERT INTO readiness_snapshots(user_id,score,source) VALUES(?,?,?)',(uid,float(result.get('probability',0)),'placement'))
            except Exception: pass
            flash('Placement prediction generated and saved.','success')
        except Exception as exc:
            flash(f'Prediction failed: {exc}','error')
    what_if=prediction_service.what_if(result['features']) if result and result.get('features') else []
    return render_template('placement.html',result=result,what_if=what_if,profile=fetch_one('SELECT * FROM profiles WHERE user_id=?',(uid,)),model_info=prediction_service.metadata)

@placement_bp.route('/report')
@login_required
def report():
    uid=session['user_db_id']
    user=fetch_one('SELECT * FROM users WHERE id=?',(uid,)); profile=fetch_one('SELECT * FROM profiles WHERE user_id=?',(uid,))
    resume=load_resume(uid); pred=_latest_prediction(uid)
    return render_template('report.html',user=user,profile=profile,resume=resume,pred=pred,
        comps=readiness_components(resume,pred,profile),readiness=calculate_readiness(resume,pred,profile),
        plan=roadmap_from_resume(resume),what_if=prediction_service.what_if(pred['features'])[:3] if pred and pred.get('features') else [],
        generated=datetime.now().strftime('%d %b %Y, %H:%M'))
