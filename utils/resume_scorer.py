"""
====================================================
Project : CareerOS AI
File    : resume_scorer.py

Purpose :
Combines Resume-JD analysis modules and calculates
an explainable Resume Score out of 100.

Author  : Atul Pal
Version : 1.0
====================================================
"""


# --------------------------------------------------
# Skill Score Calculation
# --------------------------------------------------

def calculate_skill_score(
    resume_skills,
    jd_skills
):
    """
    Calculate Hard Skill and Soft Skill scores.

    Hard Skills = 15 points
    Soft Skills = 10 points

    Returns
    -------
    dict
    """

    resume_set = {
        skill.lower()
        for skills in resume_skills.values()
        for skill in skills
    }

    jd_set = {
        skill.lower()
        for skills in jd_skills.values()
        for skill in skills
    }

    # --------------------------------------------------
    # Hard Skill Categories
    # --------------------------------------------------

    soft_skill_categories = {
        "soft skills"
    }

    jd_hard_skills = set()
    jd_soft_skills = set()

    for category, skills in jd_skills.items():

        normalized_category = category.lower()

        for skill in skills:

            skill_name = skill.lower()

            if normalized_category in soft_skill_categories:
                jd_soft_skills.add(skill_name)

            else:
                jd_hard_skills.add(skill_name)

    # --------------------------------------------------
    # Resume Soft Skills
    # --------------------------------------------------

    resume_soft_skills = set()

    for category, skills in resume_skills.items():

        if category.lower() in soft_skill_categories:

            for skill in skills:
                resume_soft_skills.add(
                    skill.lower()
                )

    # --------------------------------------------------
    # Resume Hard Skills
    # --------------------------------------------------

    resume_hard_skills = resume_set - resume_soft_skills

    # --------------------------------------------------
    # Hard Skill Match
    # --------------------------------------------------

    if jd_hard_skills:

        matched_hard = (
            resume_hard_skills.intersection(
                jd_hard_skills
            )
        )

        hard_match_percentage = (
            len(matched_hard)
            / len(jd_hard_skills)
        ) * 100

    else:

        matched_hard = set()
        hard_match_percentage = 0.0

    # --------------------------------------------------
    # Soft Skill Match
    # --------------------------------------------------

    if jd_soft_skills:

        matched_soft = (
            resume_soft_skills.intersection(
                jd_soft_skills
            )
        )

        soft_match_percentage = (
            len(matched_soft)
            / len(jd_soft_skills)
        ) * 100

    else:

        matched_soft = set()
        soft_match_percentage = 0.0

    # --------------------------------------------------
    # Convert to Points
    # --------------------------------------------------

    hard_skill_score = (
        hard_match_percentage / 100
    ) * 15

    soft_skill_score = (
        soft_match_percentage / 100
    ) * 10

    return {
        "hard_skill_score": round(
            hard_skill_score,
            2
        ),

        "soft_skill_score": round(
            soft_skill_score,
            2
        ),

        "hard_match_percentage": round(
            hard_match_percentage,
            2
        ),

        "soft_match_percentage": round(
            soft_match_percentage,
            2
        ),

        "matched_hard_skills": sorted(
            matched_hard
        ),

        "matched_soft_skills": sorted(
            matched_soft
        )
    }


# --------------------------------------------------
# Semantic Score
# --------------------------------------------------

def calculate_semantic_score(
    semantic_similarity
):
    """
    Convert semantic similarity percentage into
    a score out of 10.
    """

    semantic_score = (
        semantic_similarity / 100
    ) * 10

    return round(
        semantic_score,
        2
    )


# --------------------------------------------------
# Final Resume Score
# --------------------------------------------------

def calculate_resume_score(
    skill_result,
    semantic_similarity,
    experience_score,
    ats_score,
    credentials_score
):
    """
    Calculate final Resume Score out of 100.

    Weight distribution:

    Hard Skills        = 15
    Soft Skills        = 10
    Semantic Match     = 10
    Experience/Impact  = 30
    ATS                = 20
    Credentials        = 15
    """

    hard_skill_score = (
        skill_result["hard_skill_score"]
    )

    soft_skill_score = (
        skill_result["soft_skill_score"]
    )

    semantic_score = calculate_semantic_score(
        semantic_similarity
    )

    # --------------------------------------------------
    # Final Score
    # --------------------------------------------------

    total_score = (
        hard_skill_score
        + soft_skill_score
        + semantic_score
        + experience_score
        + ats_score
        + credentials_score
    )

    return {
        "hard_skill_score": hard_skill_score,
        "soft_skill_score": soft_skill_score,
        "semantic_score": semantic_score,
        "experience_score": experience_score,
        "ats_score": ats_score,
        "credentials_score": credentials_score,
        "total_score": round(
            min(total_score, 100),
            2
        )
    }