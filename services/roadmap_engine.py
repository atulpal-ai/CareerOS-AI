"""CareerOS Roadmap Engine: a local, deterministic planner (no external API).
Orders missing skills by prerequisite depth, inserts missing foundations, and converts effort into weeks."""
from __future__ import annotations
import math, re
from utils.skill_extractor import SKILL_CATALOG
from .skill_kb import KB, SOFT

MAX_PHASES = 8


def slug(text: str) -> str:
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')


def _entry(skill: str) -> dict:
    if skill in KB:
        return KB[skill]
    if skill in SOFT:
        return SOFT[skill]
    return {'pre': [], 'hrs': 20,
            'topics': [f'Core concepts and terminology of {skill}', 'Follow the official documentation tutorial', f'Apply {skill} in one focused practical task'],
            'project': f'Small project using {skill}, published on GitHub with a README'}


def _depth(skill: str, seen=()) -> int:
    pre = _entry(skill)['pre']
    return 0 if not pre or skill in seen else 1 + max(_depth(p, seen + (skill,)) for p in pre)


def build_roadmap(missing, have=(), hours_per_week: int = 8) -> dict:
    hpw = max(2, min(40, int(hours_per_week or 8)))
    have_l = {h.lower() for h in have}
    missing = list(dict.fromkeys(missing))
    missing_set = set(missing)
    order, seen = [], set()

    def add(skill):
        if skill in seen:
            return
        seen.add(skill)
        for p in _entry(skill)['pre']:
            if p.lower() not in have_l:
                add(p)
        order.append(skill)

    for s in sorted(missing, key=lambda s: (_depth(s), s)):
        add(s)

    phases, week = [], 1
    for skill in order[:MAX_PHASES]:
        e = _entry(skill)
        weeks = max(1, math.ceil(e['hrs'] / hpw))
        soft = skill in SOFT
        phases.append({
            'key': slug(skill), 'skill': skill, 'foundation': skill not in missing_set,
            'type': 'Soft skill' if soft else 'Technical', 'hours': e['hrs'], 'weeks': weeks,
            'start_week': week, 'end_week': week + weeks - 1, 'topics': e['topics'],
            'steps': [f"Learn: {e['topics'][0]}", f"Practice: {e['topics'][1]}", f"Deepen: {e['topics'][2]}",
                      f"Build: {e['project']}", 'Showcase: add the project link and one quantified bullet to your resume'],
            'project': e['project'],
        })
        week += weeks
    return {'phases': phases, 'total_weeks': week - 1 if phases else 0,
            'total_hours': sum(p['hours'] for p in phases), 'hours_per_week': hpw,
            'remaining': max(0, len(order) - MAX_PHASES)}


def roadmap_from_resume(resume, hours_per_week: int = 8) -> dict | None:
    if not resume:
        return None
    sm = resume.get('skill_match', {})
    have = list(sm.get('matched_skills', [])) + list(sm.get('extra_skills', []))
    return build_roadmap(sm.get('missing_skills', []), have, hours_per_week)
