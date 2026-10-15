"""
====================================================
Project : CareerOS AI
File    : ats_analyzer.py

Purpose :
Analyzes resume structure, contact information,
section headers, resume length and ATS-friendly
formatting indicators.

Author  : Atul Pal
Version : 1.0
====================================================
"""

import re


# --------------------------------------------------
# Standard Resume Sections
# --------------------------------------------------

STANDARD_SECTIONS = [
    "career objective",
    "summary",
    "professional summary",
    "education",
    "experience",
    "work experience",
    "academic projects",
    "projects",
    "technical skills",
    "skills",
    "certifications",
    "achievements",
    "soft skills",
    "internships",
    "internship",
    "coding & problem solving"
]


# --------------------------------------------------
# Contact Information
# --------------------------------------------------

def analyze_contact_information(text):
    """
    Check whether important contact information
    exists in the resume.
    """

    email_pattern = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"

    phone_pattern = r"(?:\+91[\s-]?)?[6-9]\d{9}"

    linkedin_pattern = r"(linkedin\.com|www\.linkedin\.com)"

    github_pattern = r"(github\.com|www\.github\.com)"

    result = {
        "email": bool(re.search(email_pattern, text, re.I)),
        "phone": bool(re.search(phone_pattern, text)),
        "linkedin": bool(re.search(linkedin_pattern, text, re.I)),
        "github": bool(re.search(github_pattern, text, re.I))
    }

    return result


# --------------------------------------------------
# Section Analysis
# --------------------------------------------------

def analyze_sections(text):
    """
    Detect standard resume section headings.
    """

    normalized_text = text.lower()

    found_sections = []

    for section in STANDARD_SECTIONS:

        if section in normalized_text:

            found_sections.append(section.title())

    return sorted(set(found_sections))


# --------------------------------------------------
# Resume Length Analysis
# --------------------------------------------------

def analyze_resume_length(text):
    """
    Estimate resume length based on extracted text.

    This is a text-based estimate. Exact PDF page
    count will be handled separately when needed.
    """

    word_count = len(text.split())

    if word_count < 150:

        length_status = "Too Short"

    elif word_count <= 900:

        length_status = "Suitable"

    else:

        length_status = "Long"

    return {
        "word_count": word_count,
        "status": length_status
    }


# --------------------------------------------------
# ATS Readability Analysis
# --------------------------------------------------
# --------------------------------------------------
# ATS Readability Analysis
# --------------------------------------------------

def analyze_ats_readability(text):
    """
    Analyze basic ATS readability indicators.
    """

    checks = {}

    # ----------------------------------------------
    # Detect genuinely unusual characters
    # ----------------------------------------------

    allowed_special_characters = set(
        "•·|&%+/-_:().,#@"
    )

    special_characters = [
        char
        for char in text
        if not (
            char.isalnum()
            or char.isspace()
            or char in allowed_special_characters
        )
    ]

    checks["excessive_special_characters"] = (
        len(special_characters) > 20
    )

    # ----------------------------------------------
    # Detect very long lines
    # ----------------------------------------------

    lines = text.splitlines()

    long_lines = [
        line
        for line in lines
        if len(line.strip()) > 180
    ]

    checks["very_long_lines"] = (
        len(long_lines) > 3
    )

    # ----------------------------------------------
    # Detect possible table structure
    # ----------------------------------------------

    table_indicators = [
        "\t",
        "|||",
        "___"
    ]

    checks["possible_table_structure"] = any(
        indicator in text
        for indicator in table_indicators
    )

    return checks
    # Detect very long lines
    lines = text.splitlines()

    long_lines = [
        line for line in lines
        if len(line.strip()) > 180
    ]

    checks["very_long_lines"] = len(long_lines) > 3

    # Detect presence of common table-like separators
    table_indicators = [
        "\t",
        "|||",
        "___"
    ]

    checks["possible_table_structure"] = any(
        indicator in text
        for indicator in table_indicators
    )

    return checks


# --------------------------------------------------
# ATS Score
# --------------------------------------------------

def calculate_ats_score(
    contact_info,
    sections,
    length_analysis,
    readability
):
    """
    Calculate ATS score out of 20.

    Breakdown:
    Contact Information = 5
    Section Headers     = 5
    Resume Length       = 5
    ATS Readability     = 5
    """

    score = 0

    # ----------------------------------------------
    # Contact Information / 5
    # ----------------------------------------------

    contact_count = sum(
        contact_info.values()
    )

    if contact_count == 4:
        score += 5

    elif contact_count == 3:
        score += 4

    elif contact_count == 2:
        score += 3

    elif contact_count == 1:
        score += 2

    # ----------------------------------------------
    # Section Headers / 5
    # ----------------------------------------------

    if len(sections) >= 6:
        score += 5

    elif len(sections) >= 4:
        score += 4

    elif len(sections) >= 2:
        score += 3

    elif len(sections) == 1:
        score += 1

    # ----------------------------------------------
    # Resume Length / 5
    # ----------------------------------------------

    if length_analysis["status"] == "Suitable":
        score += 5

    elif length_analysis["status"] == "Long":
        score += 3

    else:
        score += 2

    # ----------------------------------------------
    # ATS Readability / 5
    # ----------------------------------------------

    readability_issues = sum(
        readability.values()
    )

    if readability_issues == 0:
        score += 5

    elif readability_issues == 1:
        score += 3

    else:
        score += 1

    return score


# --------------------------------------------------
# Complete ATS Analysis
# --------------------------------------------------

def analyze_ats(text):
    """
    Run complete ATS analysis.

    Returns
    -------
    dict
        Complete ATS analysis result.
    """

    contact_info = analyze_contact_information(text)

    sections = analyze_sections(text)

    length_analysis = analyze_resume_length(text)

    readability = analyze_ats_readability(text)

    score = calculate_ats_score(
        contact_info,
        sections,
        length_analysis,
        readability
    )

    return {
        "contact_information": contact_info,
        "sections": sections,
        "resume_length": length_analysis,
        "readability": readability,
        "ats_score": score
    }