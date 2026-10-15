"""
====================================================
Project : CareerOS AI
File    : skill_extractor.py

Purpose :
Advanced resume skill intelligence with
skill-specific evidence attribution.

Features :
- Canonical skill detection
- Alias handling
- Section-aware extraction
- Practical/project evidence
- Certification-only evidence
- Skill-specific coding evidence
- Wrapped-line evidence handling
- Coding platform attribution
- Problem-count attribution
- False-positive protection
- Backward compatibility

Author  : Atul Pal
Version : 2.3
====================================================
"""

import re


# ==================================================
# SKILL KNOWLEDGE BASE
# ==================================================

SKILL_CATALOG = {

    # ------------------------------------------------
    # Programming Languages
    # ------------------------------------------------

    "Python": {
        "category": "Programming Languages",
        "aliases": [
            "python",
            "python3"
        ]
    },

    "C++": {
        "category": "Programming Languages",
        "aliases": [
            "c++",
            "cpp",
            "c plus plus"
        ]
    },

    "C": {
        "category": "Programming Languages",
        "aliases": [
            "c language"
        ]
    },

    "Java": {
        "category": "Programming Languages",
        "aliases": [
            "java"
        ]
    },

    "JavaScript": {
        "category": "Programming Languages",
        "aliases": [
            "javascript",
            "java script"
        ]
    },

    "TypeScript": {
        "category": "Programming Languages",
        "aliases": [
            "typescript",
            "type script"
        ]
    },

    # ------------------------------------------------
    # Databases
    # ------------------------------------------------

    "SQL": {
        "category": "Databases",
        "aliases": [
            "sql"
        ]
    },

    "MySQL": {
        "category": "Databases",
        "aliases": [
            "mysql",
            "my sql"
        ]
    },

    "PostgreSQL": {
        "category": "Databases",
        "aliases": [
            "postgresql",
            "postgres"
        ]
    },

    "MongoDB": {
        "category": "Databases",
        "aliases": [
            "mongodb",
            "mongo db"
        ]
    },

    "DBMS": {
        "category": "Databases",
        "aliases": [
            "dbms",
            "database management system"
        ]
    },

    # ------------------------------------------------
    # Data Science
    # ------------------------------------------------

    "Pandas": {
        "category": "Data Science",
        "aliases": [
            "pandas"
        ]
    },

    "NumPy": {
        "category": "Data Science",
        "aliases": [
            "numpy",
            "num py"
        ]
    },

    "Matplotlib": {
        "category": "Data Science",
        "aliases": [
            "matplotlib"
        ]
    },

    "Seaborn": {
        "category": "Data Science",
        "aliases": [
            "seaborn"
        ]
    },

    "Scikit-learn": {
        "category": "Data Science",
        "aliases": [
            "scikit-learn",
            "scikit learn",
            "sklearn"
        ]
    },

    "SciPy": {
        "category": "Data Science",
        "aliases": [
            "scipy"
        ]
    },

    # ------------------------------------------------
    # Machine Learning
    # ------------------------------------------------

    "Machine Learning": {
        "category": "Machine Learning",
        "aliases": [
            "machine learning"
        ]
    },

    "Deep Learning": {
        "category": "Machine Learning",
        "aliases": [
            "deep learning"
        ]
    },

    "Regression": {
        "category": "Machine Learning",
        "aliases": [
            "regression"
        ]
    },

    "Classification": {
        "category": "Machine Learning",
        "aliases": [
            "classification"
        ]
    },

    "Decision Tree": {
        "category": "Machine Learning",
        "aliases": [
            "decision tree",
            "decision trees"
        ]
    },

    "Random Forest": {
        "category": "Machine Learning",
        "aliases": [
            "random forest",
            "random forests"
        ]
    },

    "Logistic Regression": {
        "category": "Machine Learning",
        "aliases": [
            "logistic regression"
        ]
    },

    "Linear Regression": {
        "category": "Machine Learning",
        "aliases": [
            "linear regression"
        ]
    },

    "SVM": {
        "category": "Machine Learning",
        "aliases": [
            "svm",
            "support vector machine",
            "support vector machines"
        ]
    },

    "KNN": {
        "category": "Machine Learning",
        "aliases": [
            "knn",
            "k-nearest neighbors",
            "k nearest neighbors"
        ]
    },

    "K-Means": {
        "category": "Machine Learning",
        "aliases": [
            "k-means",
            "k means",
            "kmeans"
        ]
    },

    "PCA": {
        "category": "Machine Learning",
        "aliases": [
            "pca",
            "principal component analysis"
        ]
    },

    "XGBoost": {
        "category": "Machine Learning",
        "aliases": [
            "xgboost",
            "xg boost"
        ]
    },

    "AdaBoost": {
        "category": "Machine Learning",
        "aliases": [
            "adaboost",
            "ada boost"
        ]
    },

    # ------------------------------------------------
    # AI & NLP
    # ------------------------------------------------

    "Artificial Intelligence": {
        "category": "AI & NLP",
        "aliases": [
            "artificial intelligence"
        ]
    },

    "NLP": {
        "category": "AI & NLP",
        "aliases": [
            "nlp",
            "natural language processing"
        ]
    },

    "BERT": {
        "category": "AI & NLP",
        "aliases": [
            "bert"
        ]
    },

    "TF-IDF": {
        "category": "AI & NLP",
        "aliases": [
            "tf-idf",
            "tf idf",
            "tfidf"
        ]
    },

    "Word2Vec": {
        "category": "AI & NLP",
        "aliases": [
            "word2vec",
            "word2 vec"
        ]
    },

    "NLTK": {
        "category": "AI & NLP",
        "aliases": [
            "nltk"
        ]
    },

    "spaCy": {
        "category": "AI & NLP",
        "aliases": [
            "spacy"
        ]
    },

    "TensorFlow": {
        "category": "AI & NLP",
        "aliases": [
            "tensorflow"
        ]
    },

    "PyTorch": {
        "category": "AI & NLP",
        "aliases": [
            "pytorch"
        ]
    },

    # ------------------------------------------------
    # Tools & Platforms
    # ------------------------------------------------

    "Git": {
        "category": "Tools & Platforms",
        "aliases": [
            "git"
        ]
    },

    "GitHub": {
        "category": "Tools & Platforms",
        "aliases": [
            "github"
        ]
    },

    "Jupyter Notebook": {
        "category": "Tools & Platforms",
        "aliases": [
            "jupyter notebook",
            "jupyter"
        ]
    },

    "VS Code": {
        "category": "Tools & Platforms",
        "aliases": [
            "vs code",
            "visual studio code"
        ]
    },

    "Streamlit": {
        "category": "Tools & Platforms",
        "aliases": [
            "streamlit"
        ]
    },

    "Microsoft Azure": {
        "category": "Tools & Platforms",
        "aliases": [
            "microsoft azure",
            "azure",
            "ms azure"
        ]
    },

    "Docker": {
        "category": "Tools & Platforms",
        "aliases": [
            "docker"
        ]
    },

    # ------------------------------------------------
    # Core Computer Science
    # ------------------------------------------------

    "Data Structures": {
        "category": "Core Computer Science",
        "aliases": [
            "data structures",
            "data structure"
        ]
    },

    "Data Structures & Algorithms": {
        "category": "Core Computer Science",
        "aliases": [
            "data structures & algorithms",
            "data structures and algorithms",
            "dsa"
        ]
    },

    "Algorithms": {
        "category": "Core Computer Science",
        "aliases": [
            "algorithms",
            "algorithm"
        ]
    },

    "Object-Oriented Programming": {
        "category": "Core Computer Science",
        "aliases": [
            "object-oriented programming",
            "object oriented programming",
            "oop"
        ]
    },

    "Operating Systems": {
        "category": "Core Computer Science",
        "aliases": [
            "operating systems",
            "operating system"
        ]
    },

    "Computer Networks": {
        "category": "Core Computer Science",
        "aliases": [
            "computer networks",
            "computer networking"
        ]
    },

    # ------------------------------------------------
    # Soft Skills
    # ------------------------------------------------

    "Communication": {
        "category": "Soft Skills",
        "aliases": [
            "communication",
            "communication skills"
        ]
    },

    "Leadership": {
        "category": "Soft Skills",
        "aliases": [
            "leadership",
            "leadership skills"
        ]
    },

    "Teamwork": {
        "category": "Soft Skills",
        "aliases": [
            "teamwork",
            "team work"
        ]
    },

    "Problem Solving": {
        "category": "Soft Skills",
        "aliases": [
            "problem solving",
            "problem-solving"
        ]
    },

    "Analytical Thinking": {
        "category": "Soft Skills",
        "aliases": [
            "analytical thinking",
            "analytical skills"
        ]
    },

    "Adaptability": {
        "category": "Soft Skills",
        "aliases": [
            "adaptability",
            "adaptable"
        ]
    }
}


# ==================================================
# SECTION ALIASES
# ==================================================

SECTION_ALIASES = {

    "skills": [
        "technical skills",
        "technical skill",
        "skills",
        "skill",
        "core skills",
        "key skills",
        "professional skills",
        "technologies",
        "programming languages",
        "programming language",
        "libraries",
        "library",
        "frameworks",
        "framework",
        "frameworks/tools",
        "frameworks & tools",
        "tools",
        "tools & technologies",
        "technical tools",
        "machine learning",
        "machine learning skills",
        "ai & ml",
        "ai/ml",
        "computer science fundamentals",
        "core computer science",
        "coding & problem solving",
        "coding and problem solving",
        "soft skills",
        "soft skill",
        "communication",
        "teamwork & collaboration",
        "teamwork and collaboration",
        "problem solving",
        "analytical thinking"
    ],

    "projects": [
        "projects",
        "project",
        "academic projects",
        "academic project",
        "major projects",
        "major project",
        "minor projects",
        "minor project",
        "personal projects",
        "personal project",
        "selected projects"
    ],

    "experience": [
        "experience",
        "work experience",
        "professional experience",
        "employment",
        "employment history"
    ],

    "internships": [
        "internship",
        "internships",
        "internship experience"
    ],

    "certifications": [
        "certifications",
        "certification",
        "certificates",
        "certificate",
        "certificates & certifications"
    ],

    "education": [
        "education",
        "academic background",
        "academic qualifications"
    ]
}


# ==================================================
# CODING PLATFORMS
# ==================================================

CODING_PLATFORMS = [
    "leetcode",
    "codechef",
    "hackerrank",
    "geeksforgeeks",
    "gfg",
    "codeforces",
    "coding ninjas",
    "codingninjas"
]


# ==================================================
# CODING ACTIVITY PATTERNS
# ==================================================

CODING_ACTIVITY_PATTERNS = [

    r"\b\d[\d,]*\+?\s*"
    r"(?:coding\s+)?"
    r"(?:problems?|questions?)\b",

    r"\b(?:solved|completed|attempted)\b"
    r".{0,100}"
    r"\b(?:problems?|questions?)\b",

    r"\bcompetitive\s+programming\b",

    r"\bcompetitive\s+coding\b",

    r"\b(?:coding|programming)\s+contests?\b",

    r"\bpracticed\b"
    r".{0,80}"
    r"\b(?:dsa|data\s+structures?\s+and\s+algorithms?)\b"
]


# ==================================================
# TEXT NORMALIZATION
# ==================================================

def normalize_text(text):
    """
    Normalize resume text.
    """

    text = text.lower()

    text = text.replace(
        "\u00a0",
        " "
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# ==================================================
# LINE CLEANING
# ==================================================

def _clean_line(line):
    """
    Remove common bullets and numbering.
    """

    line = line.replace(
        "\u00a0",
        " "
    ).strip()

    line = re.sub(
        r"^[•●○▪▫◦‣⁃*\-–—→➜➤»]+\s*",
        "",
        line
    )

    line = re.sub(
        r"^\(?\d{1,3}\)?[.)]\s*",
        "",
        line
    )

    return line.strip()


# ==================================================
# SECTION DETECTION
# ==================================================

def _detect_section(line):

    cleaned = _clean_line(
        line
    )

    normalized = normalize_text(
        cleaned
    )

    normalized = re.sub(
        r"[:|]+$",
        "",
        normalized
    ).strip()

    for section, aliases in (
        SECTION_ALIASES.items()
    ):

        for alias in aliases:

            if normalized == normalize_text(
                alias
            ):

                return section

    return None


# ==================================================
# SECTION SEGMENTATION
# ==================================================

def _get_section_lines(text):
    """
    Split resume into logical sections.
    """

    sections = {}

    current_section = None

    for raw_line in text.splitlines():

        line = raw_line.strip()

        if not line:
            continue

        detected_section = _detect_section(
            line
        )

        if detected_section:

            current_section = (
                detected_section
            )

            sections.setdefault(
                current_section,
                []
            )

            continue

        if current_section:

            sections[
                current_section
            ].append(
                line
            )

    return sections


# ==================================================
# ALIAS MATCHING
# ==================================================

def _find_alias_matches(
    text,
    aliases
):

    matches = []

    normalized = normalize_text(
        text
    )

    for alias in aliases:

        pattern = (
            r"(?<!\w)"
            + re.escape(
                normalize_text(alias)
            )
            + r"(?!\w)"
        )

        if re.search(
            pattern,
            normalized,
            re.I
        ):

            matches.append(
                alias
            )

    return matches


# ==================================================
# CODING ACTIVITY DETECTION
# ==================================================

def _is_coding_activity_line(line):

    normalized = normalize_text(
        line
    )

    return any(
        re.search(
            pattern,
            normalized,
            re.I
        )
        for pattern
        in CODING_ACTIVITY_PATTERNS
    )


# ==================================================
# CODING PLATFORM DETECTION
# ==================================================

def _get_coding_platforms(line):

    normalized = normalize_text(
        line
    )

    platforms = []

    for platform in CODING_PLATFORMS:

        pattern = (
            r"(?<!\w)"
            + re.escape(platform)
            + r"(?!\w)"
        )

        if re.search(
            pattern,
            normalized,
            re.I
        ):

            platforms.append(
                platform
            )

    return sorted(
        set(platforms)
    )


# ==================================================
# PROBLEM COUNT EXTRACTION
# ==================================================

def _get_problem_count(text):

    normalized = normalize_text(
        text
    )

    patterns = [

        r"\b(\d[\d,]*)\+?\s*"
        r"(?:coding\s+)?"
        r"(?:problems?|questions?)\b",

        r"\b(?:solved|completed|attempted)\s+"
        r"(\d[\d,]*)\+?\s*"
        r"(?:coding\s+)?"
        r"(?:problems?|questions?)\b"
    ]

    maximum = 0

    for pattern in patterns:

        match = re.search(
            pattern,
            normalized,
            re.I
        )

        if not match:
            continue

        try:

            value = int(
                match.group(1)
                .replace(",", "")
            )

            maximum = max(
                maximum,
                value
            )

        except ValueError:

            pass

    return maximum


# ==================================================
# EVIDENCE WINDOW BUILDER
# ==================================================

def _build_evidence_windows(text):
    """
    Build small evidence windows from adjacent
    resume lines.

    This handles PDF extraction such as:

        Solved 50+ problems on LeetCode
        using C++ and Python.

    without merging unrelated sections.

    Window rules:
        - current line
        - current + next line
        - current + previous line
        - maximum 3 adjacent lines

    A section heading breaks the window.
    """

    lines = [
        _clean_line(line)
        for line in text.splitlines()
        if _clean_line(line)
    ]

    windows = []

    for index, line in enumerate(lines):

        # Never cross a section heading.
        if _detect_section(line):
            continue

        candidates = [
            line
        ]

        # Next line
        if index + 1 < len(lines):

            next_line = lines[
                index + 1
            ]

            if not _detect_section(
                next_line
            ):

                candidates.append(
                    next_line
                )

        # Previous line
        if index - 1 >= 0:

            previous_line = lines[
                index - 1
            ]

            if not _detect_section(
                previous_line
            ):

                candidates.insert(
                    0,
                    previous_line
                )

        # Remove duplicate lines
        candidates = list(
            dict.fromkeys(
                candidates
            )
        )

        window = " ".join(
            candidates
        )

        windows.append(
            {
                "text": window,
                "lines": candidates
            }
        )

    return windows


# ==================================================
# GENERIC CODING EVIDENCE
# ==================================================

def detect_coding_evidence(text):
    """
    Detect coding evidence while preserving
    the exact evidence window.
    """

    evidence_windows = []

    platforms = set()

    problem_count = 0

    seen = set()

    for item in _build_evidence_windows(
        text
    ):

        window = item[
            "text"
        ]

        if not _is_coding_activity_line(
            window
        ):
            continue

        normalized_window = (
            normalize_text(window)
        )

        if normalized_window in seen:
            continue

        seen.add(
            normalized_window
        )

        evidence_windows.append(
            item
        )

        platforms.update(
            _get_coding_platforms(
                window
            )
        )

        problem_count = max(
            problem_count,
            _get_problem_count(
                window
            )
        )

    evidence_lines = []

    for item in evidence_windows:

        evidence_lines.extend(
            item["lines"]
        )

    return {

        "evidence_lines":
            list(
                dict.fromkeys(
                    evidence_lines
                )
            ),

        "evidence_windows":
            evidence_windows,

        "platforms":
            sorted(platforms),

        "problem_count":
            problem_count,

        "has_coding_evidence":
            bool(evidence_windows)
    }


# ==================================================
# SKILL-SPECIFIC CODING EVIDENCE
# ==================================================

def _get_skill_coding_evidence(
    skill,
    text
):
    """
    Attribute coding evidence only when the skill
    occurs inside the SAME evidence window.

    Example:

        Solved 80+ problems on LeetCode
        using C++.

    C++ receives:
        Coding Evidence
        LeetCode
        80 problems

    But a DSA mention somewhere else does NOT
    inherit that evidence.
    """

    evidence_lines = []

    evidence_windows = []

    platforms = set()

    problem_count = 0

    seen = set()

    for item in _build_evidence_windows(
        text
    ):

        window = item[
            "text"
        ]

        if not _is_coding_activity_line(
            window
        ):
            continue

        if not _skill_appears_in_text(
            skill,
            window
        ):
            continue

        normalized_window = (
            normalize_text(window)
        )

        if normalized_window in seen:
            continue

        seen.add(
            normalized_window
        )

        evidence_windows.append(
            item
        )

        evidence_lines.extend(
            item["lines"]
        )

        platforms.update(
            _get_coding_platforms(
                window
            )
        )

        problem_count = max(
            problem_count,
            _get_problem_count(
                window
            )
        )

    return {

        "evidence_lines":
            list(
                dict.fromkeys(
                    evidence_lines
                )
            ),

        "evidence_windows":
            evidence_windows,

        "platforms":
            sorted(platforms),

        "problem_count":
            problem_count,

        "has_coding_evidence":
            bool(evidence_windows)
    }


# ==================================================
# SKILL IN TEXT
# ==================================================

def _skill_appears_in_text(
    skill,
    text
):

    metadata = SKILL_CATALOG.get(
        skill
    )

    if not metadata:
        return False

    return bool(
        _find_alias_matches(
            text,
            metadata[
                "aliases"
            ]
        )
    )


# ==================================================
# EVIDENCE TYPE
# ==================================================

def _classify_evidence(
    sections,
    coding_evidence=False
):

    sections = set(
        sections
    )

    practical = bool(
        sections
        & {
            "projects",
            "experience",
            "internships"
        }
    )

    certification_only = (
        "certifications" in sections
        and not practical
        and "skills" not in sections
    )

    if practical:

        return "Practical Evidence"

    if coding_evidence:

        return "Coding Evidence"

    if certification_only:

        return "Certification Only"

    if "skills" in sections:

        return "Mention Only"

    return "Mention Only"


# ==================================================
# EVIDENCE STRENGTH
# ==================================================

def _calculate_strength(
    sections,
    mention_count,
    coding_evidence=False
):

    sections = set(
        sections
    )

    practical = bool(
        sections
        & {
            "projects",
            "experience",
            "internships"
        }
    )

    if practical and mention_count >= 2:

        return "Strong"

    if practical:

        return "Moderate"

    if coding_evidence:

        return "Strong"

    if (
        "skills" in sections
        and mention_count >= 2
    ):

        return "Moderate"

    if "certifications" in sections:

        return "Certification Only"

    if "skills" in sections:

        return "Mention Only"

    return "Weak"


# ==================================================
# ADVANCED SKILL INTELLIGENCE
# ==================================================

def extract_skill_intelligence(text):
    """
    Extract detailed skill intelligence with
    skill-specific evidence attribution.
    """

    section_lines = _get_section_lines(
        text
    )

    normalized_text = normalize_text(
        text
    )

    results = {}

    for skill, metadata in (
        SKILL_CATALOG.items()
    ):

        aliases = metadata[
            "aliases"
        ]

        # ------------------------------------------
        # Detect skill
        # ------------------------------------------

        matched_aliases = (
            _find_alias_matches(
                text,
                aliases
            )
        )

        if not matched_aliases:

            continue

        # ------------------------------------------
        # Mention count
        # ------------------------------------------

        mention_count = 0

        for alias in matched_aliases:

            pattern = (
                r"(?<!\w)"
                + re.escape(
                    normalize_text(alias)
                )
                + r"(?!\w)"
            )

            mention_count += len(
                re.findall(
                    pattern,
                    normalized_text,
                    re.I
                )
            )

        # ------------------------------------------
        # Section evidence
        # ------------------------------------------

        matched_sections = set()

        evidence_lines = []

        for section, lines in (
            section_lines.items()
        ):

            for line in lines:

                if _find_alias_matches(
                    line,
                    aliases
                ):

                    matched_sections.add(
                        section
                    )

                    evidence_lines.append(
                        _clean_line(line)
                    )

        # ------------------------------------------
        # Skill-specific coding evidence
        # ------------------------------------------

        coding_data = (
            _get_skill_coding_evidence(
                skill,
                text
            )
        )

        has_coding_evidence = (
            coding_data[
                "has_coding_evidence"
            ]
        )

        # ------------------------------------------
        # Evidence type
        # ------------------------------------------

        evidence_type = (
            _classify_evidence(
                matched_sections,
                coding_evidence=(
                    has_coding_evidence
                )
            )
        )

        # ------------------------------------------
        # Evidence strength
        # ------------------------------------------

        evidence_strength = (
            _calculate_strength(
                matched_sections,
                mention_count,
                coding_evidence=(
                    has_coding_evidence
                )
            )
        )

        # ------------------------------------------
        # Final result
        # ------------------------------------------

        results[skill] = {

            "category":
                metadata[
                    "category"
                ],

            "matched_aliases":
                sorted(
                    set(
                        matched_aliases
                    )
                ),

            "sections":
                sorted(
                    matched_sections
                ),

            "mention_count":
                mention_count,

            "evidence_type":
                evidence_type,

            "evidence_strength":
                evidence_strength,

            "evidence_lines":
                list(
                    dict.fromkeys(
                        evidence_lines
                    )
                ),

            "coding_evidence":
                has_coding_evidence,

            "coding_platforms":
                coding_data[
                    "platforms"
                ],

            "coding_problem_count":
                coding_data[
                    "problem_count"
                ],

            "coding_evidence_lines":
                coding_data[
                    "evidence_lines"
                ],

            "coding_evidence_windows":
                coding_data[
                    "evidence_windows"
                ]
        }

    return results


# ==================================================
# BACKWARD COMPATIBILITY
# ==================================================

def extract_skills(text):
    """
    Existing API preserved.

    Returns:

        {
            category: [skills]
        }
    """

    intelligence = (
        extract_skill_intelligence(
            text
        )
    )

    extracted = {}

    for skill, data in (
        intelligence.items()
    ):

        category = data[
            "category"
        ]

        extracted.setdefault(
            category,
            []
        ).append(
            skill
        )

    for category in extracted:

        extracted[category] = sorted(
            set(
                extracted[category]
            )
        )

    return extracted


# ==================================================
# TOTAL SKILL COUNT
# ==================================================

def get_total_skill_count(
    extracted_skills
):
    """
    Return total unique skill count.
    """

    all_skills = []

    for skills in (
        extracted_skills.values()
    ):

        all_skills.extend(
            skills
        )

    return len(
        set(
            all_skills
        )
    )