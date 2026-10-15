"""
====================================================
Project : CareerOS AI
File    : experience_analyzer.py

Purpose :
Extract structured experience, project, internship,
achievement, coding and impact evidence.

Author  : Atul Pal
Version : 2.1
====================================================
"""

import re
from typing import Dict, List


# --------------------------------------------------
# Strong Action Verbs
# --------------------------------------------------

ACTION_VERBS = [
    "developed", "implemented", "built", "designed", "created",
    "optimized", "automated", "improved", "analyzed", "engineered",
    "integrated", "deployed", "configured", "evaluated", "tested",
    "trained", "predicted", "processed", "performed", "managed",
    "led", "solved", "generated", "visualized", "achieved",
    "delivered", "reduced", "increased", "launched", "architected",
    "debugged", "validated", "refactored", "streamlined",
    "forecasted", "modeled", "migrated", "monitored"
]


# --------------------------------------------------
# Section Aliases
# --------------------------------------------------

SECTION_ALIASES = {

    "experience": {
        "experience",
        "work experience",
        "professional experience",
        "employment",
        "employment history",
        "work history"
    },

    "internships": {
        "internship",
        "internships",
        "internship experience",
        "industrial training",
        "training experience"
    },

    "projects": {
        "project",
        "projects",
        "academic project",
        "academic projects",
        "key projects",
        "personal projects",
        "selected projects",
        "major projects",
        "minor projects"
    },

    "achievements": {
        "achievement",
        "achievements",
        "accomplishment",
        "accomplishments",
        "awards",
        "honors",
        "honours"
    },

    "coding": {
        "coding & problem solving",
        "coding and problem solving",
        "competitive programming",
        "coding profiles",
        "problem solving"
    }
}


# --------------------------------------------------
# Formatting
# --------------------------------------------------

BULLET_CHARS = r"•●○▪▫◦‣⁃*\-–—→➜➤»"

ENTRY_PREFIX_RE = re.compile(
    rf"^\s*(?:"
    rf"\(?\d{{1,3}}\)?[.)]\s*|"
    rf"\(?[A-Za-z]\)?[.)]\s*|"
    rf"[{BULLET_CHARS}]\s*"
    rf")",
    re.UNICODE
)


DATE_RE = re.compile(
    r"\b(?:19|20)\d{2}\b"
    r"|\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)"
    r"[a-z]*\.?\s+(?:19|20)\d{2}\b",
    re.I
)


# --------------------------------------------------
# Text Helpers
# --------------------------------------------------

def _normalize_line(line: str) -> str:

    line = line.replace("\u00a0", " ")

    return re.sub(
        r"\s+",
        " ",
        line
    ).strip()


def _clean_prefix(line: str) -> str:

    return ENTRY_PREFIX_RE.sub(
        "",
        line
    ).strip()


def _section_key(line: str) -> str:

    value = _normalize_line(
        line
    ).lower()

    value = re.sub(
        r"[:|]+$",
        "",
        value
    ).strip()

    for canonical, aliases in SECTION_ALIASES.items():

        if value in aliases:

            return canonical

    return ""


# --------------------------------------------------
# Section Extraction
# --------------------------------------------------

def _split_sections(text: str) -> Dict[str, List[str]]:

    sections = {}

    current = None

    for raw_line in text.splitlines():

        line = _normalize_line(raw_line)

        if not line:
            continue

        section = _section_key(line)

        if section:

            current = section

            sections.setdefault(
                section,
                []
            )

            continue

        if current:

            sections[current].append(
                line
            )

    return sections


# --------------------------------------------------
# Action Verbs
# --------------------------------------------------

def detect_action_verbs(text: str) -> List[str]:

    normalized = text.lower()

    found = []

    for verb in ACTION_VERBS:

        if re.search(
            rf"\b{re.escape(verb)}\b",
            normalized
        ):

            found.append(
                verb.title()
            )

    return sorted(
        set(found)
    )


# --------------------------------------------------
# Impact Patterns
# --------------------------------------------------

PERCENT_RE = re.compile(
    r"\b\d+(?:\.\d+)?\s?%"
)

COUNT_PLUS_RE = re.compile(
    r"\b\d[\d,]*\+"
)

MULTIPLIER_RE = re.compile(
    r"\b\d+(?:\.\d+)?\s?[xX]\b"
)

CURRENCY_RE = re.compile(
    r"(?:₹|\$|€|£)\s?\d+(?:,\d+)*(?:\.\d+)?"
)

RANK_RE = re.compile(
    r"\b(?:rank|ranking|top)\s*#?\s*\d+\b",
    re.I
)


# --------------------------------------------------
# Excluded Numeric Context
# --------------------------------------------------

def _is_non_impact_line(line: str) -> bool:

    low = line.lower()

    excluded = [

        "cgpa",
        "gpa",
        "percentage",

        "class x",
        "class xi",
        "class xii",
        "class 10",
        "class 12",

        "date of birth",
        "phone",
        "mobile",
        "email",

        "graduation",
        "current cgpa"
    ]

    return any(
        item in low
        for item in excluded
    )


# --------------------------------------------------
# Impact Metrics
# --------------------------------------------------

def detect_impact_metrics(text: str) -> List[str]:

    found = []

    for raw_line in text.splitlines():

        line = _normalize_line(
            raw_line
        )

        if not line:
            continue

        if _is_non_impact_line(line):
            continue

        # ------------------------------------------
        # IMPORTANT:
        # 80+ LeetCode problems is coding evidence,
        # NOT professional impact.
        # ------------------------------------------

        coding_count = re.search(
            r"\b\d[\d,]*\+\s*"
            r"(?:leetcode|problems?|questions?)\b",
            line,
            re.I
        )

        # Percentage
        found.extend(
            match.group(0)
            for match in PERCENT_RE.finditer(
                line
            )
        )

        # Multipliers
        found.extend(
            match.group(0)
            for match in MULTIPLIER_RE.finditer(
                line
            )
        )

        # Currency
        found.extend(
            match.group(0)
            for match in CURRENCY_RE.finditer(
                line
            )
        )

        # Ranking
        found.extend(
            match.group(0)
            for match in RANK_RE.finditer(
                line
            )
        )

        # Generic count only if it is NOT
        # a coding problem count.
        if not coding_count:

            found.extend(
                match.group(0)
                for match in COUNT_PLUS_RE.finditer(
                    line
                )
            )

    return sorted(
        set(found)
    )


# --------------------------------------------------
# Impact Statements
# --------------------------------------------------

def detect_impact_statements(
    text: str
) -> List[str]:

    statements = []

    for raw_line in text.splitlines():

        line = _normalize_line(
            raw_line
        )

        if not line:
            continue

        if _is_non_impact_line(line):
            continue

        low = line.lower()

        has_action = any(
            re.search(
                rf"\b{re.escape(verb)}\b",
                low
            )
            for verb in ACTION_VERBS
        )

        # Coding achievement should NOT become
        # professional impact statement.
        coding_count = re.search(
            r"\b\d[\d,]*\+\s*"
            r"(?:leetcode|problems?|questions?)\b",
            line,
            re.I
        )

        has_metric = any(
            pattern.search(line)
            for pattern in [

                PERCENT_RE,
                MULTIPLIER_RE,
                CURRENCY_RE,
                RANK_RE

            ]
        )

        if (
            COUNT_PLUS_RE.search(line)
            and not coding_count
        ):

            has_metric = True

        if (
            has_action
            and has_metric
            and not coding_count
        ):

            statements.append(
                _clean_prefix(line)
            )

    return list(
        dict.fromkeys(
            statements
        )
    )


# --------------------------------------------------
# Deployment Evidence
# --------------------------------------------------

def detect_deployment_evidence(
    text: str
) -> List[str]:

    deployment_patterns = {

        "deployed":
            r"\bdeployed\b",

        "deployment":
            r"\bdeployment\b",

        "streamlit_cloud":
            r"\b(?:deployed|hosted|published)\b"
            r".{0,80}\bstreamlit\b"
            r"|"
            r"\bstreamlit\b.{0,80}"
            r"\b(?:cloud|deployed|hosted|published)\b",

        "heroku":
            r"\b(?:deployed|hosted|published)\b"
            r".{0,80}\bheroku\b"
            r"|"
            r"\bheroku\b.{0,80}"
            r"\b(?:deployed|hosted|published)\b",

        "vercel":
            r"\b(?:deployed|hosted|published)\b"
            r".{0,80}\bvercel\b"
            r"|"
            r"\bvercel\b.{0,80}"
            r"\b(?:deployed|hosted|published)\b",

        "netlify":
            r"\b(?:deployed|hosted|published)\b"
            r".{0,80}\bnetlify\b"
            r"|"
            r"\bnetlify\b.{0,80}"
            r"\b(?:deployed|hosted|published)\b",

        "aws_deployment":
            r"\b(?:deployed|hosted|published|production)\b"
            r".{0,80}\baws\b"
            r"|"
            r"\baws\b.{0,80}"
            r"\b(?:deployed|hosted|published|production)\b",

        "azure_deployment":
            r"\b(?:deployed|hosted|published|production)\b"
            r".{0,80}\bazure\b"
            r"|"
            r"\bazure\b.{0,80}"
            r"\b(?:deployed|hosted|published|production)\b",

        "docker":
            r"\b(?:deployed|containerized|production)\b"
            r".{0,80}\bdocker\b"
            r"|"
            r"\bdocker\b.{0,80}"
            r"\b(?:deployed|containerized|production)\b"
    }

    found = set()

    for raw_line in text.splitlines():

        line = _normalize_line(
            raw_line
        )

        for name, pattern in deployment_patterns.items():

            if re.search(
                pattern,
                line,
                re.I
            ):

                found.add(
                    name
                )

    return sorted(
        found
    )


# --------------------------------------------------
# Coding Evidence
# --------------------------------------------------

def detect_coding_evidence(
    text: str
) -> dict:
    """
    Detect genuine coding/problem-solving evidence.

    Important:
    Generic mentions such as Data Structures, Algorithms,
    DBMS or Problem Solving are NOT treated as coding
    achievements unless supported by coding activity,
    platform evidence, counts, or explicit participation.
    """

    evidence_lines = []

    platforms = set()

    problem_count = 0

    # --------------------------------------------------
    # Strong coding evidence patterns
    # --------------------------------------------------

    coding_patterns = [

        # Quantified coding activity
        r"\b\d[\d,]*\+\s*"
        r"(?:leetcode|problems?|questions?|coding problems?)\b",

        # Coding platforms
        r"\bleetcode\b",
        r"\bcodechef\b",
        r"\bhackerrank\b",
        r"\bgeeksforgeeks\b",
        r"\bgfg\b",

        # Explicit competitive programming
        r"\bcompetitive programming\b",

        # Explicit coding activity
        r"\bcoding problems?\b",
        r"\bsolved\b.{0,60}\bproblems?\b",
        r"\bcompleted\b.{0,60}\bproblems?\b",

        # Contest participation
        r"\bcoding contest\b",
        r"\bprogramming contest\b",
        r"\bcompetitive coding\b",

        # Explicit coding practice
        r"\bpracticed\b.{0,60}\bcoding\b",
        r"\bpracticed\b.{0,60}\bprogramming\b"
    ]

    # --------------------------------------------------
    # Process line-by-line
    # --------------------------------------------------

    for raw_line in text.splitlines():

        line = _normalize_line(
            raw_line
        )

        if not line:
            continue

        low = line.lower()

        # --------------------------------------------------
        # Generic skill statements should NOT qualify
        # --------------------------------------------------

        generic_skill_only = (

            (
                "data structures"
                in low
                or "algorithms"
                in low
                or "problem solving"
                in low
            )

            and not (
                "leetcode"
                in low
                or "codechef"
                in low
                or "hackerrank"
                in low
                or "geeksforgeeks"
                in low
                or "gfg"
                in low
                or "competitive programming"
                in low
                or "competitive coding"
                in low
                or "coding contest"
                in low
                or "programming contest"
                in low
                or re.search(
                    r"\b\d[\d,]*\+\s*"
                    r"(?:problems?|questions?|coding problems?)\b",
                    low
                )
            )
        )

        if generic_skill_only:
            continue

        # --------------------------------------------------
        # Strong coding evidence
        # --------------------------------------------------

        matched = any(
            re.search(
                pattern,
                low,
                re.I
            )
            for pattern in coding_patterns
        )

        if matched:

            evidence_lines.append(
                _clean_prefix(line)
            )

        # --------------------------------------------------
        # Platforms
        # --------------------------------------------------

        for platform in [

            "leetcode",
            "codechef",
            "hackerrank",
            "geeksforgeeks",
            "gfg"

        ]:

            if re.search(
                rf"\b{re.escape(platform)}\b",
                low
            ):

                platforms.add(
                    platform
                )

        # --------------------------------------------------
        # Problem count
        # --------------------------------------------------

        count_patterns = [

            r"\b(\d[\d,]*)\+\s*"
            r"(?:leetcode|problems?|questions?)\b",

            r"\b(?:solved|completed)\s+"
            r"(\d[\d,]*)\+?\s*"
            r"(?:problems?|questions?)\b"

        ]

        for pattern in count_patterns:

            match = re.search(
                pattern,
                low,
                re.I
            )

            if match:

                try:

                    problem_count = max(
                        problem_count,
                        int(
                            match.group(1)
                            .replace(",", "")
                        )
                    )

                except ValueError:
                    pass

    return {

        "evidence_lines":
            list(
                dict.fromkeys(
                    evidence_lines
                )
            ),

        "platforms":
            sorted(
                platforms
            ),

        "problem_count":
            problem_count
    }

# --------------------------------------------------
# Experience Evidence
# --------------------------------------------------

def _extract_entries(
    lines: List[str]
) -> List[str]:

    entries = []

    for line in lines:

        cleaned = _clean_prefix(
            line
        )

        if not cleaned:
            continue

        # Don't treat normal bullet sentences
        # as separate jobs/projects.
        if cleaned.endswith(
            (".", "!", "?")
        ):
            continue

        low = cleaned.lower()

        first_word = re.sub(
            r"[^a-z]",
            "",
            low.split()[0]
        )

        if first_word in [

            "developed",
            "built",
            "created",
            "implemented",
            "designed",
            "worked",
            "managed",
            "led",
            "analyzed",
            "used",
            "performed",
            "achieved",
            "trained"

        ]:

            continue

        if (
            DATE_RE.search(cleaned)
            or "|" in cleaned
            or " - " in cleaned
            or " at " in low
            or " @ " in cleaned
        ):

            entries.append(
                cleaned
            )

    return list(
        dict.fromkeys(
            entries
        )
    )


def analyze_experience_evidence(
    text: str
) -> dict:

    sections = _split_sections(
        text
    )

    experience_entries = _extract_entries(
        sections.get(
            "experience",
            []
        )
    )

    internship_entries = _extract_entries(
        sections.get(
            "internships",
            []
        )
    )

    project_entries = _extract_entries(
        sections.get(
            "projects",
            []
        )
    )

    achievements = [

        _clean_prefix(line)

        for line in sections.get(
            "achievements",
            []
        )

        if _clean_prefix(line)

    ]

    return {

        "experience_evidence":
            bool(
                sections.get(
                    "experience"
                )
            ),

        "internship_evidence":
            bool(
                sections.get(
                    "internships"
                )
            ),

        "project_evidence":
            bool(
                sections.get(
                    "projects"
                )
            ),

        "experience_entries":
            experience_entries,

        "internship_entries":
            internship_entries,

        "project_entries":
            project_entries,

        "experience_count":
            len(
                experience_entries
            ),

        "internship_count":
            len(
                internship_entries
            ),

        "project_count":
            len(
                project_entries
            ),

        "achievement_evidence":
            achievements,

        "achievement_count":
            len(
                achievements
            )
    }


# --------------------------------------------------
# Experience Score
# --------------------------------------------------

def calculate_experience_score(
    action_verbs,
    impact_metrics,
    impact_statements,
    evidence
):

    score = 0

    experience_count = evidence.get(
        "experience_count",
        0
    )

    internship_count = evidence.get(
        "internship_count",
        0
    )

    project_count = evidence.get(
        "project_count",
        0
    )

    # ----------------------------------------------
    # Work / Internship Evidence
    # ----------------------------------------------

    if experience_count >= 2:

        score += 8

    elif experience_count == 1:

        score += 6

    if internship_count >= 2:

        score += 6

    elif internship_count == 1:

        score += 5

    score = min(
        score,
        10
    )

    # ----------------------------------------------
    # Projects
    # ----------------------------------------------

    if project_count >= 3:

        score += 8

    elif project_count == 2:

        score += 7

    elif project_count == 1:

        score += 5

    # ----------------------------------------------
    # Genuine Impact
    # ----------------------------------------------

    impact_count = len(
        impact_statements
    )

    if impact_count >= 4:

        score += 5

    elif impact_count >= 2:

        score += 4

    elif impact_count == 1:

        score += 2

    # ----------------------------------------------
    # Deployment Evidence
    # ----------------------------------------------

    deployment_count = len(
        evidence.get(
            "deployment_evidence",
            []
        )
    )

    if deployment_count >= 3:

        score += 3

    elif deployment_count >= 1:

        score += 2

    # ----------------------------------------------
    # Coding / Achievement Evidence
    # ----------------------------------------------

    coding = evidence.get(
        "coding_evidence",
        {}
    )

    has_coding = bool(

        coding.get(
            "platforms"
        )

        or coding.get(
            "problem_count"
        )

        or coding.get(
            "evidence_lines"
        )
    )

    has_achievements = (
        evidence.get(
            "achievement_count",
            0
        ) > 0
    )

    if (
        has_coding
        or has_achievements
    ):

        score += 2

    # ----------------------------------------------
    # Action Verbs
    # ----------------------------------------------
    # Action verbs cannot dominate the score.

    action_count = len(
        action_verbs
    )

    has_real_experience = (

        project_count > 0
        or experience_count > 0
        or internship_count > 0

    )

    if (
        action_count >= 5
        and has_real_experience
    ):

        score += 2

    elif (
        action_count >= 2
        and has_real_experience
    ):

        score += 1

    return min(
        score,
        30
    )


# --------------------------------------------------
# Complete Analysis
# --------------------------------------------------

def analyze_experience(
    text: str
) -> dict:

    action_verbs = detect_action_verbs(
        text
    )

    impact_metrics = detect_impact_metrics(
        text
    )

    impact_statements = detect_impact_statements(
        text
    )

    evidence = analyze_experience_evidence(
        text
    )

    # Technology is separate from deployment.
    technology_terms = []

    low_text = text.lower()

    for term in [

        "streamlit",
        "docker",
        "aws",
        "azure",
        "tensorflow",
        "pytorch",
        "scikit-learn",
        "pandas",
        "numpy"

    ]:

        if re.search(
            rf"\b{re.escape(term)}\b",
            low_text
        ):

            technology_terms.append(
                term
            )

    evidence[
        "technology_evidence"
    ] = sorted(
        set(
            technology_terms
        )
    )

    evidence[
        "deployment_evidence"
    ] = detect_deployment_evidence(
        text
    )

    evidence[
        "coding_evidence"
    ] = detect_coding_evidence(
        text
    )

    score = calculate_experience_score(

        action_verbs,

        impact_metrics,

        impact_statements,

        evidence

    )

    return {

        "action_verbs":
            action_verbs,

        "impact_metrics":
            impact_metrics,

        "impact_statements":
            impact_statements,

        "experience_evidence":
            evidence,

        "experience_score":
            score
    }
