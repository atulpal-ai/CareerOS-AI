"""
====================================================
Project : CareerOS AI
File    : resume_parser.py

Purpose :
Extracts text from PDF resumes using pdfplumber.

Author  : Atul Pal
Version : 1.0
====================================================
"""

import pdfplumber


def extract_text_from_pdf(file):
    """
    Extract text from all pages of a PDF resume.

    Parameters
    ----------
    file : file-like object
        Uploaded PDF resume.

    Returns
    -------
    str
        Extracted resume text.
    """

    extracted_text = []

    with pdfplumber.open(file) as pdf:

        for page in pdf.pages:

            page_text = page.extract_text()

            if page_text:
                extracted_text.append(page_text)

    return "\n".join(extracted_text).strip()