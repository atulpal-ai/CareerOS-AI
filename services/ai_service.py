"""CareerOS AI Coach: fully local, context-aware guidance built on the platform's own engines (no external API)."""
from __future__ import annotations
from utils.scoring import score_of
from .roadmap_engine import roadmap_from_resume

SOURCE = 'careeros-local'


def coach_response(question, profile, resume, pred):
    q = (question or '').lower()
    rm = roadmap_from_resume(resume) if resume else None
    parts = []
    if resume:
        parts.append(f"Your latest resume score is {score_of(resume):.0f}/100 with {resume.get('skill_match', {}).get('match_percentage', 0)}% skill coverage.")
    if pred:
        parts.append(f"Your placement probability is {pred.get('probability', 0)}% ({pred.get('readiness', 'Needs Improvement')}).")
    if not resume and not pred:
        parts.append('Complete your profile, run the placement prediction and analyze a resume so I can personalise advice.')
    if any(w in q for w in ('roadmap', 'learn', 'skill', 'study', 'plan', 'next')) and rm and rm['phases']:
        top = rm['phases'][:3]
        parts.append('Your next steps: ' + '; '.join(f"{p['skill']} (about {p['weeks']} wk, project: {p['project']})" for p in top) + f". Full plan: about {rm['total_weeks']} weeks at {rm['hours_per_week']} h/week.")
    elif any(w in q for w in ('resume', 'ats', 'cv')):
        parts.append('Quantify results in every bullet, mirror the job description keywords honestly, keep one page, and use standard section headings.')
        if resume and resume.get('skill_match', {}).get('missing_skills'):
            parts.append('Missing keywords to work in once you have evidence: ' + ', '.join(resume['skill_match']['missing_skills'][:6]) + '.')
    elif any(w in q for w in ('placement', 'chance', 'ready', 'probab')):
        gaps = (pred or {}).get('gaps', [])
        parts.append(('Biggest profile gaps: ' + ', '.join(gaps[:4]) + '. ') if gaps else '')
        parts.append("Open the Placement page's What-if simulator to see which single improvement raises your probability most.")
    elif rm and rm['phases']:
        parts.append(f"Start with {rm['phases'][0]['skill']}: {rm['phases'][0]['project']}.")
    return ' '.join(p for p in parts if p), SOURCE
