"""Helpers that normalise stored analysis results (old rows stored final_score as a dict)."""
from __future__ import annotations


def score_of(resume) -> float:
    v = (resume or {}).get('final_score', 0)
    if isinstance(v, dict):
        v = v.get('total_score', 0)
    try:
        return round(float(v), 2)
    except (TypeError, ValueError):
        return 0.0


def normalize_resume(resume):
    if not resume:
        return resume
    if isinstance(resume.get('final_score'), dict):
        resume.setdefault('score_breakdown', resume['final_score'])
    resume['final_score'] = score_of(resume)
    return resume
