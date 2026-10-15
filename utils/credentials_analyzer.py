"""
====================================================
Project : CareerOS AI
File    : credentials_analyzer.py

Purpose :
Extract structured education, certification and
project evidence from resume text.

Design :
- Section-aware parsing
- Formatting-independent entry detection
- Conservative entity counting
- Backward-compatible result keys
- Explainable scoring

Author  : Atul Pal
Version : 2.0
====================================================
"""

import re
from typing import Dict, List, Tuple


# --------------------------------------------------
# Education Indicators
# --------------------------------------------------

DEGREE_PATTERNS = {
    "MCA": r"\bmca\b",
    "B.Sc.": r"\bb\.?\s*sc\.?\b",
    "Bachelor": r"\bbachelor(?:'s)?\b",
    "Master": r"\bmaster(?:'s)?\b",
    "B.Tech": r"\bb\.?\s*tech\.?\b",
    "M.Tech": r"\bm\.?\s*tech\.?\b",
    "BCA": r"\bbca\b",
    "MBA": r"\bmba\b",
    "PhD": r"\bph\.?\s*d\.?\b",
    "B.E.": r"\bb\.\s*e\.?\b|\bb\s+e\.\b",
    "M.E.": r"\bm\.\s*e\.?\b|\bm\s+e\.\b",
}


# --------------------------------------------------
# Section Heading Variants
# --------------------------------------------------

# Broader section headings are used as boundaries so that
# an unknown-but-common section (for example Soft Skills) does not
# get accidentally absorbed into the previous section.
COMMON_SECTION_HEADINGS = {
    "career objective", "objective", "summary", "professional summary",
    "profile", "education", "educational background", "academic background",
    "academic qualifications", "qualifications",
    "experience", "work experience", "professional experience",
    "employment", "internship", "internships",
    "projects", "project", "academic projects", "academic project",
    "key projects", "personal projects", "selected projects",
    "major projects", "minor projects",
    "technical skills", "skills", "core skills",
    "soft skills", "certifications", "certification", "certificates",
    "achievements", "accomplishments", "coding & problem solving",
    "coding and problem solving", "publications", "awards",
    "extracurricular activities", "languages", "interests",
    "hobbies", "references", "contact", "contact information"
}

SECTION_ALIASES = {
    "education": {
        "education",
        "educational background",
        "academic background",
        "academic qualifications",
        "qualifications",
        "education qualifications",
    },
    "certifications": {
        "certifications",
        "certification",
        "certificates",
        "professional certifications",
        "professional certificates",
        "licenses and certifications",
        "licenses & certifications",
    },
    "projects": {
        "projects",
        "project",
        "academic projects",
        "academic project",
        "key projects",
        "key project",
        "personal projects",
        "personal project",
        "selected projects",
        "major projects",
        "minor projects",
    },
}


# --------------------------------------------------
# Generic Resume Formatting
# --------------------------------------------------

BULLET_CHARS = r"•●○▪▫◦‣⁃*\-–—→➜➤»"

ENTRY_PREFIX_RE = re.compile(
    rf"^\s*(?:"
    rf"\(?\d{{1,3}}\)?[.)]\s*|"
    rf"\(?[A-Za-z]\)?[.)]\s*|"
    rf"[{BULLET_CHARS}]\s*"
    rf")",
    re.UNICODE,
)

DATE_RE = re.compile(
    r"\b(?:19|20)\d{2}\b"
    r"|\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)"
    r"[a-z]*\.?\s+(?:19|20)\d{2}\b",
    re.I,
)

SENTENCE_STARTERS = {
    "developed", "built", "created", "designed", "implemented",
    "used", "performed", "achieved", "evaluated", "integrated",
    "worked", "managed", "led", "analyzed", "optimized",
    "responsible", "assisted", "contributed", "participated",
    "learned", "practiced", "solved", "delivered", "trained",
}


def _normalize_line(line: str) -> str:
    """Normalize whitespace and common PDF extraction artifacts."""
    line = line.replace("\u00a0", " ")
    line = re.sub(r"\s+", " ", line)
    return line.strip()


def _clean_entry_prefix(line: str) -> str:
    """Remove bullets/numbering without changing the entry content."""
    cleaned = ENTRY_PREFIX_RE.sub("", line).strip()
    return cleaned


def _heading_key(line: str) -> str:
    """
    Convert a possible heading to a canonical section name.

    Handles headings such as:
    'CERTIFICATIONS', 'Professional Certifications:', etc.
    """
    value = _normalize_line(line).lower()
    value = re.sub(r"[:|]+$", "", value).strip()
    value = re.sub(r"\s+", " ", value)

    for canonical, aliases in SECTION_ALIASES.items():
        if value in aliases:
            return canonical

    return ""


def _split_resume_sections(text: str) -> Dict[str, List[str]]:
    """
    Split resume text into known sections.

    Unknown sections are ignored for credential extraction,
    but their content still acts as a boundary.
    """
    raw_lines = text.splitlines()
    sections: Dict[str, List[str]] = {}
    current = None

    for raw in raw_lines:
        line = _normalize_line(raw)

        if not line:
            continue

        heading = _heading_key(line)

        if heading:
            current = heading
            sections.setdefault(current, [])
            continue

        # Common non-target sections are still boundaries.
        normalized_heading = re.sub(r"[:|]+$", "", line.lower()).strip()
        if normalized_heading in COMMON_SECTION_HEADINGS:
            current = None
            continue

        if current is not None:
            sections[current].append(line)

    return sections


def _is_new_section_heading(line: str) -> bool:
    return bool(_heading_key(line))


def _looks_like_sentence(line: str) -> bool:
    """
    Detect descriptive bullet/sentence lines rather than entity titles.
    """
    cleaned = _clean_entry_prefix(line)
    words = cleaned.lower().split()

    if not words:
        return False

    first_word = re.sub(r"[^a-z]", "", words[0])
    if first_word in SENTENCE_STARTERS:
        return True

    if len(words) > 18:
        return True

    if cleaned.endswith((".", "!", "?")):
        return True

    return False


def _looks_like_title(line: str) -> bool:
    """
    Heuristic for an entity/title line.

    This intentionally favors precision over aggressive counting.
    """
    cleaned = _clean_entry_prefix(line)

    if not cleaned:
        return False

    if _looks_like_sentence(cleaned):
        return False

    # Common metadata/description labels should not become entries.
    lower = cleaned.lower()
    if lower.startswith((
        "technologies:", "technology:", "tech stack:",
        "role:", "responsibilities:", "description:",
        "duration:", "location:", "company:",
        "university:", "college:"
    )):
        return False

    # Titles commonly contain separators, dates or role metadata.
    if DATE_RE.search(cleaned):
        return True

    if "|" in cleaned:
        return True

    # Short title-like lines are reasonable standalone entries.
    return len(cleaned.split()) <= 12


def _extract_section_entries(
    lines: List[str],
    section: str
) -> List[str]:
    """
    Extract likely entity entries from a section.

    Handles:
    - bullets
    - numbered lists
    - lettered lists
    - arrows and other symbols
    - plain unbulleted lines
    - title + descriptive bullets
    """
    if not lines:
        return []

    entries: List[str] = []

    # First pass: detect explicit entry prefixes.
    prefixed = []
    for line in lines:
        prefix_match = ENTRY_PREFIX_RE.match(line)
        prefixed.append((line, bool(prefix_match)))

    # If the section contains bullet/number formatting, distinguish
    # title-like bullets from descriptive bullets.
    has_explicit_entries = any(flag for _, flag in prefixed)

    if has_explicit_entries:
        for line, has_prefix in prefixed:
            cleaned = _clean_entry_prefix(line)

            if not cleaned:
                continue

            if section == "certifications":
                # Certification lists are generally one certification
                # per prefixed line. Avoid treating long descriptions
                # as separate certifications.
                if has_prefix and len(cleaned.split()) <= 30:
                    entries.append(cleaned)

            elif section == "projects":
                if has_prefix and _looks_like_title(cleaned):
                    entries.append(cleaned)

            elif section == "education":
                if has_prefix and (
                    any(re.search(p, cleaned, re.I)
                        for p in DEGREE_PATTERNS.values())
                    or len(cleaned.split()) <= 18
                ):
                    entries.append(cleaned)

    # Second pass: plain title lines. This is important for resumes
    # that omit bullets completely.
    if section in {"certifications", "projects", "education"}:
        for line in lines:
            if ENTRY_PREFIX_RE.match(line):
                continue

            cleaned = _clean_entry_prefix(line)
            if not cleaned:
                continue

            if section == "certifications":
                # A plain certification line is accepted if it contains
                # certification-like wording, an issuer marker, or is
                # short enough to be a title.
                low = cleaned.lower()
                cert_signal = any(token in low for token in (
                    "certificate", "certification", "certified",
                    "credential", "fundamentals", "professional",
                    "job simulation", "course"
                ))
                if cert_signal and len(cleaned.split()) <= 30:
                    entries.append(cleaned)

            elif section == "projects":
                if _looks_like_title(cleaned):
                    entries.append(cleaned)

            elif section == "education":
                degree_signal = any(
                    re.search(pattern, cleaned, re.I)
                    for pattern in DEGREE_PATTERNS.values()
                )
                if degree_signal:
                    entries.append(cleaned)

    # Deduplicate while preserving order.
    unique = []
    seen = set()

    for entry in entries:
        normalized = re.sub(r"\s+", " ", entry).strip()
        key = normalized.lower()
        if key not in seen:
            seen.add(key)
            unique.append(normalized)

    return unique


# --------------------------------------------------
# Education
# --------------------------------------------------

def analyze_education(text: str) -> dict:
    """
    Extract education entries and degree evidence.
    """
    sections = _split_resume_sections(text)
    education_lines = sections.get("education", [])

    degrees_found = []

    for degree_name, pattern in DEGREE_PATTERNS.items():
        if re.search(pattern, text, re.I):
            degrees_found.append(degree_name)

    education_entries = _extract_section_entries(
        education_lines,
        "education"
    )

    # If section extraction is unavailable, degree-bearing lines are
    # used as a conservative fallback.
    if not education_entries:
        for line in text.splitlines():
            cleaned = _clean_entry_prefix(_normalize_line(line))
            if not cleaned:
                continue

            if any(
                re.search(pattern, cleaned, re.I)
                for pattern in DEGREE_PATTERNS.values()
            ):
                education_entries.append(cleaned)

    education_entries = list(dict.fromkeys(education_entries))

    # Count degree-level qualifications by education entry, rather
    # than counting overlapping labels such as "MCA" + "Master".
    specific_degree_names = [
        "MCA", "B.Sc.", "B.Tech", "M.Tech", "BCA",
        "MBA", "PhD", "B.E.", "M.E."
    ]

    canonical_degree_entries = []

    for entry in education_entries:
        matched_specific = [
            name
            for name in specific_degree_names
            if re.search(DEGREE_PATTERNS[name], entry, re.I)
        ]

        if matched_specific:
            canonical_degree_entries.append(matched_specific[0])
        elif re.search(DEGREE_PATTERNS["Bachelor"], entry, re.I):
            canonical_degree_entries.append("Bachelor")
        elif re.search(DEGREE_PATTERNS["Master"], entry, re.I):
            canonical_degree_entries.append("Master")

    return {
        "education_section": bool(education_lines),
        "education_entries": education_entries,
        "education_count": len(education_entries),
        "degrees_found": sorted(set(degrees_found)),
        "degree_count": len(canonical_degree_entries),
        "degree_types": sorted(set(canonical_degree_entries)),
    }


# --------------------------------------------------
# Certifications
# --------------------------------------------------

def analyze_certifications(text: str) -> dict:
    """
    Extract actual certification entries.

    Important:
    Company/issuer names such as Microsoft, IBM, AWS, Google,
    Infosys or Forage are NOT treated as separate certifications.
    """
    sections = _split_resume_sections(text)
    certification_lines = sections.get("certifications", [])

    entries = _extract_section_entries(
        certification_lines,
        "certifications"
    )

    return {
        "certification_section": bool(certification_lines),
        "certification_entries": entries,
        "certifications_count": len(entries),

        # Backward-compatible field. It is intentionally no longer
        # used for counting certifications.
        "certification_keywords": sorted(set(
            keyword
            for keyword in (
                "certified", "certification", "certificate",
                "microsoft", "azure", "infosys", "forage",
                "upgrad", "aws", "google", "ibm"
            )
            if re.search(rf"\b{re.escape(keyword)}\b", text, re.I)
        )),
    }


# --------------------------------------------------
# Projects
# --------------------------------------------------

def analyze_projects(text: str) -> dict:
    """
    Extract project titles without counting their descriptive bullets
    as separate projects.
    """
    sections = _split_resume_sections(text)
    project_lines = sections.get("projects", [])

    entries = _extract_section_entries(
        project_lines,
        "projects"
    )

    return {
        "project_section": bool(project_lines),
        "project_entries": entries,
        "projects_count": len(entries),

        # Backward-compatible field.
        "project_indicators": sorted(set(
            keyword
            for keyword in (
                "project", "projects", "developed", "built",
                "implemented", "designed", "machine learning",
                "streamlit", "python"
            )
            if re.search(
                rf"\b{re.escape(keyword)}\b",
                text,
                re.I
            )
        )),
    }


# --------------------------------------------------
# Credentials Score
# --------------------------------------------------

def calculate_credentials_score(
    education: dict,
    certifications: dict,
    projects: dict
) -> int:
    """
    Calculate Education & Credentials score out of 15.

    Education       = 7
    Certifications  = 4
    Projects        = 4

    Counts are now based on extracted entities, not keyword frequency.
    """
    score = 0

    education_count = education.get(
        "education_count",
        0
    )

    certification_count = certifications.get(
        "certifications_count",
        0
    )

    project_count = projects.get(
        "projects_count",
        0
    )

    # Education / 7
    if education_count >= 3:
        score += 7
    elif education_count == 2:
        score += 6
    elif education_count == 1:
        score += 4
    elif education.get("education_section"):
        score += 2

    # Certifications / 4
    if certification_count >= 4:
        score += 4
    elif certification_count >= 2:
        score += 3
    elif certification_count == 1:
        score += 2
    elif certifications.get("certification_section"):
        score += 1

    # Projects / 4
    if project_count >= 3:
        score += 4
    elif project_count == 2:
        score += 3
    elif project_count == 1:
        score += 2
    elif projects.get("project_section"):
        score += 1

    return min(score, 15)


# --------------------------------------------------
# Complete Credentials Analysis
# --------------------------------------------------

def analyze_credentials(text: str) -> dict:
    """
    Run complete education, certification and project analysis.
    """
    education = analyze_education(text)
    certifications = analyze_certifications(text)
    projects = analyze_projects(text)

    score = calculate_credentials_score(
        education,
        certifications,
        projects
    )

    return {
        "education": education,
        "certifications": certifications,
        "projects": projects,
        "credentials_score": score
    }
