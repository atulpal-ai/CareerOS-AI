"""
====================================================
Project : CareerOS AI
File    : skill_matcher.py

Purpose :
Compares resume skills with job-description skills
and calculates matched skills, missing skills,
extra skills, and skill-match percentage.

Author  : Atul Pal
Version : 1.0
====================================================
"""


# --------------------------------------------------
# Flatten Skills
# --------------------------------------------------

def flatten_skills(skill_dict):
    """
    Convert categorized skills into one unique set.
    """

    all_skills = []

    for skills in skill_dict.values():
        all_skills.extend(skills)

    return {
        skill.strip().lower()
        for skill in all_skills
    }


# --------------------------------------------------
# Create Display Mapping
# --------------------------------------------------

def create_display_mapping(skill_dict):
    """
    Create lowercase skill -> original skill mapping.
    """

    mapping = {}

    for skills in skill_dict.values():

        for skill in skills:

            normalized_skill = skill.strip().lower()

            mapping[normalized_skill] = skill

    return mapping


# --------------------------------------------------
# Match Resume Skills with JD Skills
# --------------------------------------------------

def match_skills(resume_skills, jd_skills):
    """
    Compare resume skills with job-description skills.

    Returns
    -------
    dict
        Matched, missing, extra skills and percentage.
    """

    # Convert both skill dictionaries into unique sets
    resume_set = flatten_skills(resume_skills)
    jd_set = flatten_skills(jd_skills)

    # Preserve original display names
    resume_mapping = create_display_mapping(resume_skills)
    jd_mapping = create_display_mapping(jd_skills)

    # --------------------------------------------------
    # Find Matches
    # --------------------------------------------------

    matched_set = resume_set.intersection(jd_set)

    # --------------------------------------------------
    # Find Missing Skills
    # --------------------------------------------------

    missing_set = jd_set - resume_set

    # --------------------------------------------------
    # Find Extra Skills
    # --------------------------------------------------

    extra_set = resume_set - jd_set

    # --------------------------------------------------
    # Calculate Match Percentage
    # --------------------------------------------------

    if jd_set:

        match_percentage = (
            len(matched_set) / len(jd_set)
        ) * 100

    else:

        match_percentage = 0.0

    # --------------------------------------------------
    # Convert Back to Original Skill Names
    # --------------------------------------------------

    matched_skills = sorted(
        resume_mapping[skill]
        for skill in matched_set
    )

    missing_skills = sorted(
        jd_mapping[skill]
        for skill in missing_set
    )

    extra_skills = sorted(
        resume_mapping[skill]
        for skill in extra_set
    )

    # --------------------------------------------------
    # Final Result
    # --------------------------------------------------

    return {
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "extra_skills": extra_skills,
        "match_percentage": round(
            match_percentage,
            2
        )
    }