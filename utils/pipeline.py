"""
====================================================
Project : CareerOS AI
File    : pipeline.py

Purpose :
Connects all resume analysis modules into one
complete AI-powered analysis pipeline.

Author  : Atul Pal
Version : 1.0
====================================================
"""

from .resume_parser import extract_text_from_pdf
from .skill_extractor import extract_skills
from .jd_analyzer import analyze_job_description
from .skill_matcher import match_skills
from .semantic_matcher import calculate_semantic_similarity
from .ats_analyzer import analyze_ats
from .experience_analyzer import analyze_experience
from .credentials_analyzer import analyze_credentials
from .resume_scorer import (
    calculate_skill_score,
    calculate_resume_score
)


# --------------------------------------------------
# Complete Resume Analysis
# --------------------------------------------------

def analyze_resume(
    resume_file,
    job_description
):
    """
    Run the complete CareerOS AI resume analysis.

    Parameters
    ----------
    resume_file :
        Uploaded resume PDF file or compatible
        file-like object.

    job_description : str
        Job description provided by the user.

    Returns
    -------
    dict
        Complete resume analysis result.
    """

    # --------------------------------------------------
    # 1. Extract Resume Text
    # --------------------------------------------------

    resume_text = extract_text_from_pdf(
        resume_file
    )

    if not resume_text.strip():

        raise ValueError(
            "Could not extract text from the resume."
        )

    # --------------------------------------------------
    # 2. Extract Resume Skills
    # --------------------------------------------------

    resume_skills = extract_skills(
        resume_text
    )

    # --------------------------------------------------
    # 3. Analyze Job Description
    # --------------------------------------------------

    jd_skills = analyze_job_description(
    job_description
)

    # --------------------------------------------------
    # 4. Match Resume Skills with JD Skills
    # --------------------------------------------------

    skill_match_result = match_skills(
        resume_skills,
        jd_skills
    )

    # --------------------------------------------------
    # 5. Semantic Similarity
    # --------------------------------------------------

    semantic_similarity = (
        calculate_semantic_similarity(
            resume_text,
            job_description
        )
    )

    # --------------------------------------------------
    # 6. ATS Analysis
    # --------------------------------------------------

    ats_result = analyze_ats(
        resume_text
    )

    # --------------------------------------------------
    # 7. Experience & Impact Analysis
    # --------------------------------------------------

    experience_result = analyze_experience(
        resume_text
    )

    # --------------------------------------------------
    # 8. Education & Credentials
    # --------------------------------------------------

    credentials_result = analyze_credentials(
        resume_text
    )

    # --------------------------------------------------
    # 9. Calculate Skill Score
    # --------------------------------------------------

    skill_score_result = calculate_skill_score(
        resume_skills,
        jd_skills
    )

    # --------------------------------------------------
    # 10. Calculate Final Resume Score
    # --------------------------------------------------

    score_breakdown = calculate_resume_score(
        skill_result=skill_score_result,
        semantic_similarity=semantic_similarity,
        experience_score=experience_result[
            "experience_score"
        ],
        ats_score=ats_result[
            "ats_score"
        ],
        credentials_score=credentials_result[
            "credentials_score"
        ]
    )

    # --------------------------------------------------
    # 11. Return Complete Result
    # --------------------------------------------------

    return {

        # Resume
        "resume_text": resume_text,

        # Resume Skills
        "resume_skills": resume_skills,

        # JD
        "job_description": job_description,
        "jd_skills": jd_skills,

        # Skill Matching
        "skill_match": skill_match_result,

        # Semantic Similarity
        "semantic_similarity": semantic_similarity,

        # ATS
        "ats": ats_result,

        # Experience
        "experience": experience_result,

        # Credentials
        "credentials": credentials_result,

        # Skill Score
        "skill_score": skill_score_result,

        # Final Score
        "score_breakdown": score_breakdown,
        "final_score": score_breakdown["total_score"]
    }