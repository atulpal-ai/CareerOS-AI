"""Resume analysis, skill-gap and roadmap routes."""
from __future__ import annotations
import json

from flask import (
    Blueprint, flash, render_template,
    request, session, current_app
)
from database.db import execute, fetch_all
from .main import login_required, load_resume
from services.roadmap_engine import roadmap_from_resume
from utils.security import csrf_protect, audit

resume_bp = Blueprint('resume', __name__)


@resume_bp.route('/resume-analyzer', methods=['GET', 'POST'])
@login_required
@csrf_protect
def analyzer():
    uid = session['user_db_id']
    result = None

    if request.method == 'POST':
        pdf = request.files.get('resume')
        jd = request.form.get('job_description', '').strip()

        if not pdf or not pdf.filename or not pdf.filename.lower().endswith('.pdf'):
            flash('Please upload a PDF resume.', 'error')

        elif pdf.stream.read(5) != b'%PDF-':
            pdf.stream.seek(0)
            flash('That file is not a valid PDF.', 'error')

        elif not jd or len(jd) < 30:
            pdf.stream.seek(0)
            flash(
                'Please provide a meaningful job description '
                '(at least 30 characters).',
                'error'
            )

        else:
            try:
                pdf.stream.seek(0)

                from utils.pipeline import analyze_resume

                result = analyze_resume(pdf, jd)
                result.pop('resume_text', None)

                # Public demo: do not save uploaded PDF files.
                execute(
                    'INSERT INTO resume_analyses'
                    '(user_id, original_filename, job_description, result_json)'
                    ' VALUES (?, ?, ?, ?)',
                    (
                        uid,
                        'demo-resume.pdf',
                        jd,
                        json.dumps(result, default=str)
                    )
                )

                audit(uid, 'resume_analyzed', {'source': 'demo'})

                try:
                    execute(
                        'INSERT INTO readiness_snapshots'
                        '(user_id, score, source) VALUES (?, ?, ?)',
                        (
                            uid,
                            float(result.get('final_score', 0)),
                            'resume'
                        )
                    )
                except Exception:
                    current_app.logger.warning(
                        'Could not save readiness snapshot',
                        exc_info=True
                    )

                flash('Resume analysis completed successfully.', 'success')

            except Exception:
                current_app.logger.exception('Resume analysis failed')
                flash(
                    'Resume analysis failed. '
                    'Please try another PDF or job description.',
                    'error'
                )

    else:
        flash(
            'Public portfolio demo: use dummy resumes and test data only. '
            'Do not submit personal or confidential information.',
            'info'
        )
        result = load_resume(uid)

    return render_template('resume_analyzer.html', result=result)


@resume_bp.route('/skill-gap')
@login_required
def skill_gap():
    return render_template(
        'skill_gap.html',
        result=load_resume(session['user_db_id'])
    )


@resume_bp.route('/roadmap')
@login_required
def roadmap():
    uid = session['user_db_id']
    resume = load_resume(uid)

    try:
        hpw = int(request.args.get('hpw', 8))
    except ValueError:
        hpw = 8

    plan = roadmap_from_resume(resume, hpw)

    done = {
        r['task_key']
        for r in fetch_all(
            'SELECT task_key FROM roadmap_progress '
            'WHERE user_id=? AND completed=1',
            (uid,)
        )
    }

    return render_template(
        'roadmap.html',
        result=resume,
        plan=plan,
        done=done
    )
