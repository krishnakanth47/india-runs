"""
TalentRank AI — Shared Helper Utilities
==========================================
Date parsing, text cleaning, config loading, and other shared utilities.
"""
import re
import yaml
import hashlib
import json
from datetime import date, datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

_config_cache: Optional[Dict[str, Any]] = None


def load_config(config_path: str = "config/config.yaml") -> Dict[str, Any]:
    """
    Load and cache the YAML configuration file.

    Args:
        config_path: Path to config.yaml.

    Returns:
        Configuration dictionary.
    """
    global _config_cache
    if _config_cache is None:
        with open(config_path, "r", encoding="utf-8") as f:
            _config_cache = yaml.safe_load(f)
    return _config_cache


def reset_config_cache() -> None:
    """Reset the config cache (useful for testing)."""
    global _config_cache
    _config_cache = None


# ---------------------------------------------------------------------------
# Text Utilities
# ---------------------------------------------------------------------------

def clean_text(text: str) -> str:
    """
    Normalize text: lowercase, remove special characters, collapse whitespace.

    Args:
        text: Raw input string.

    Returns:
        Cleaned, lowercase string.
    """
    if not text:
        return ""
    text = text.lower()
    text = re.sub(r"[^\w\s\-\+\#\.]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def extract_years_from_text(text: str) -> Tuple[Optional[float], Optional[float]]:
    """
    Extract experience range from free-form text using regex patterns.

    Handles patterns like:
        - "5-8 years", "5 to 8 years"
        - "minimum 5 years", "at least 5 years"
        - "5+ years", "more than 5 years"

    Args:
        text: Raw text (usually JD content).

    Returns:
        Tuple of (min_years, max_years). Either can be None if not found.
    """
    text_lower = text.lower()

    # Pattern: "X-Y years" or "X to Y years"
    range_pattern = r"(\d+(?:\.\d+)?)\s*(?:[-–to]+)\s*(\d+(?:\.\d+)?)\s*\+?\s*years?"
    match = re.search(range_pattern, text_lower)
    if match:
        return float(match.group(1)), float(match.group(2))

    # Pattern: "X+ years" or "more than X years" or "at least X years"
    plus_pattern = r"(?:at\s+least|minimum|min\.?|more\s+than|over|>)\s*(\d+(?:\.\d+)?)\s*\+?\s*years?"
    match = re.search(plus_pattern, text_lower)
    if match:
        return float(match.group(1)), None

    # Pattern: standalone "X years"
    single_pattern = r"(\d+(?:\.\d+)?)\s*\+?\s*years?\s+(?:of\s+)?(?:experience|exp)"
    match = re.search(single_pattern, text_lower)
    if match:
        val = float(match.group(1))
        return max(0, val - 2), val + 3

    return None, None


# ---------------------------------------------------------------------------
# Date Utilities
# ---------------------------------------------------------------------------

def parse_date(date_str: Optional[str]) -> Optional[date]:
    """
    Parse an ISO-format date string (YYYY-MM-DD) to a date object.

    Args:
        date_str: Date string or None.

    Returns:
        date object or None.
    """
    if not date_str:
        return None
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return None


def months_between(start: Optional[date], end: Optional[date]) -> int:
    """
    Calculate months between two dates.

    Args:
        start: Start date.
        end: End date (uses today if None).

    Returns:
        Integer number of months (minimum 0).
    """
    if start is None:
        return 0
    if end is None:
        end = date.today()
    delta_months = (end.year - start.year) * 12 + (end.month - start.month)
    return max(0, delta_months)


def today() -> date:
    """Return today's date (injectable for deterministic testing)."""
    return date.today()


# ---------------------------------------------------------------------------
# Candidate Text Building
# ---------------------------------------------------------------------------

def build_candidate_text(candidate: Dict[str, Any]) -> str:
    """
    Build a concatenated text blob from all candidate fields for TF-IDF indexing.

    Includes: headline, summary, titles, skill names, career descriptions,
    education fields, certifications.

    Args:
        candidate: Raw candidate dictionary from JSONL.

    Returns:
        Single cleaned text string.
    """
    parts: List[str] = []

    profile = candidate.get("profile", {})
    parts.append(profile.get("headline", ""))
    parts.append(profile.get("summary", ""))
    parts.append(profile.get("current_title", ""))
    parts.append(profile.get("current_industry", ""))

    for job in candidate.get("career_history", []):
        parts.append(job.get("title", ""))
        parts.append(job.get("company", ""))
        parts.append(job.get("industry", ""))
        parts.append(job.get("description", ""))

    for skill in candidate.get("skills", []):
        parts.append(skill.get("name", ""))

    for edu in candidate.get("education", []):
        parts.append(edu.get("degree", ""))
        parts.append(edu.get("field_of_study", ""))
        parts.append(edu.get("institution", ""))

    for cert in candidate.get("certifications", []):
        parts.append(cert.get("name", ""))
        parts.append(cert.get("issuer", ""))

    return clean_text(" ".join(filter(None, parts)))


# ---------------------------------------------------------------------------
# Hashing / Deduplication
# ---------------------------------------------------------------------------

def candidate_hash(candidate: Dict[str, Any]) -> str:
    """
    Compute a stable MD5 hash of a candidate's key profile fields
    for duplicate detection.

    Args:
        candidate: Candidate dictionary.

    Returns:
        Hex digest string.
    """
    profile = candidate.get("profile", {})
    key_data = {
        "name": profile.get("anonymized_name", ""),
        "headline": profile.get("headline", ""),
        "current_title": profile.get("current_title", ""),
        "years_of_experience": profile.get("years_of_experience", 0),
        "skills": sorted([s.get("name", "") for s in candidate.get("skills", [])]),
    }
    raw = json.dumps(key_data, sort_keys=True)
    return hashlib.md5(raw.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# Skills Utilities
# ---------------------------------------------------------------------------

def get_candidate_skills(candidate: Dict[str, Any]) -> List[str]:
    """
    Extract clean skill names from candidate data.

    Args:
        candidate: Candidate dictionary.

    Returns:
        List of lowercase skill name strings.
    """
    return [
        s.get("name", "").lower().strip()
        for s in candidate.get("skills", [])
        if s.get("name")
    ]


def get_candidate_skill_text(candidate: Dict[str, Any]) -> str:
    """
    Build a text string of all skill names + career text for embedding.

    Args:
        candidate: Candidate dictionary.

    Returns:
        Joined skill text for semantic embedding.
    """
    skills = get_candidate_skills(candidate)
    profile = candidate.get("profile", {})
    headline = profile.get("headline", "")
    current_title = profile.get("current_title", "")

    career_titles = [
        j.get("title", "") for j in candidate.get("career_history", [])
    ]

    cert_names = [c.get("name", "") for c in candidate.get("certifications", [])]

    parts = [headline, current_title] + career_titles + skills + cert_names
    return clean_text(" ".join(filter(None, parts)))
