"""
====================================================
Project : CareerOS AI
File    : jd_analyzer.py

Purpose :
Analyzes a Job Description (JD) and extracts
required technical and soft skills.

Author  : Atul Pal
Version : 1.0
====================================================
"""

from .skill_extractor import extract_skills


# --------------------------------------------------
# Analyze Job Description
# --------------------------------------------------

def analyze_job_description(jd_text):
    """
    Extract skills from a Job Description.

    Parameters
    ----------
    jd_text : str
        Job description text.

    Returns
    -------
    dict
        Categorized skills extracted from the JD.
    """

    return extract_skills(jd_text)


# --------------------------------------------------
# Get Required Skills
# --------------------------------------------------

def get_required_skills(jd_skills):
    """
    Return all unique skills extracted from JD.

    Parameters
    ----------
    jd_skills : dict
        Categorized JD skills.

    Returns
    -------
    list
        Unique required skills.
    """

    all_skills = []

    for skills in jd_skills.values():
        all_skills.extend(skills)

    return sorted(set(all_skills))