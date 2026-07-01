"""
TalentRank AI — Job Description Parser
=========================================
Parses a job description DOCX/text into a structured JobRequirements object.
Uses spaCy NER + regex patterns + skill taxonomy for robust extraction.
"""
import re
import json
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import List, Optional, Dict, Any

from utils.logger import get_logger
from utils.helpers import load_config, clean_text, extract_years_from_text
from parser.skill_taxonomy import SKILL_TO_FAMILY, expand_skills

logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# Data Model
# ---------------------------------------------------------------------------

@dataclass
class JobRequirements:
    """
    Structured representation of a parsed Job Description.
    All fields have sensible defaults to handle incomplete JDs.
    """
    title: str = "AI Engineer"
    required_skills: List[str] = field(default_factory=list)
    preferred_skills: List[str] = field(default_factory=list)
    min_experience: float = 3.0
    max_experience: float = 8.0
    education_level: str = "bachelors"
    education_field: str = "computer science"
    certifications: List[str] = field(default_factory=list)
    industry: str = "Technology"
    work_mode: str = "hybrid"
    location: str = ""
    raw_text: str = ""
    jd_embedding_text: str = ""   # Concatenated text used for embedding

    def to_dict(self) -> Dict[str, Any]:
        """Convert to plain dictionary."""
        return asdict(self)

    def to_json(self) -> str:
        """Serialize to JSON string for logging/debugging."""
        return json.dumps(self.to_dict(), indent=2)


# ---------------------------------------------------------------------------
# Parser Implementation
# ---------------------------------------------------------------------------

class JobParser:
    """
    Parses a Job Description into a structured JobRequirements object.

    Supports:
        - .docx files (via python-docx)
        - Plain text strings
        - .txt files

    Extraction methods:
        - Regex for experience ranges
        - spaCy NER for entities (optional, degrades gracefully)
        - Skill taxonomy lookup for skills
        - Pattern matching for work mode, education, certifications
    """

    # Patterns for required vs preferred sections
    REQUIRED_SECTION_PATTERNS = [
        r"required\s+(?:skills?|qualifications?|experience)",
        r"must\s+have",
        r"mandatory",
        r"minimum\s+requirements?",
    ]
    PREFERRED_SECTION_PATTERNS = [
        r"preferred\s+(?:skills?|qualifications?)",
        r"nice\s+to\s+have",
        r"good\s+to\s+have",
        r"bonus",
        r"plus",
        r"desired",
    ]

    WORK_MODE_MAP = {
        "remote": "remote",
        "work from home": "remote",
        "wfh": "remote",
        "hybrid": "hybrid",
        "on.?site": "onsite",
        "in.?office": "onsite",
        "flexible": "flexible",
    }

    EDUCATION_LEVEL_MAP = {
        r"ph\.?d": "phd",
        r"doctorate": "phd",
        r"m\.?tech": "masters",
        r"m\.?e\.?\b": "masters",
        r"m\.?sc": "masters",
        r"master": "masters",
        r"mba": "mba",
        r"b\.?tech": "bachelors",
        r"b\.?e\.?\b": "bachelors",
        r"b\.?sc": "bachelors",
        r"bachelor": "bachelors",
        r"diploma": "diploma",
    }

    CERTIFICATION_KEYWORDS = [
        "aws", "azure", "gcp", "google cloud", "tensorflow", "pytorch",
        "kubernetes", "docker", "pmp", "scrum", "agile", "certified",
        "certification", "certificate", "associate", "professional",
        "databricks", "snowflake", "coursera", "udacity"
    ]

    def __init__(self, config_path: str = "config/config.yaml"):
        self.config = load_config(config_path)
        self._nlp = None  # Lazy load spaCy

    def _load_spacy(self):
        """Lazy-load spaCy model (degrades gracefully if not installed)."""
        if self._nlp is None:
            try:
                import spacy
                self._nlp = spacy.load("en_core_web_sm")
                logger.debug("spaCy en_core_web_sm loaded successfully.")
            except Exception as e:
                logger.warning(f"spaCy not available: {e}. Falling back to regex-only parsing.")
                self._nlp = False  # Mark as unavailable
        return self._nlp

    def parse_docx(self, docx_path: str) -> JobRequirements:
        """
        Parse a .docx Job Description file.

        Args:
            docx_path: Path to the .docx file.

        Returns:
            JobRequirements dataclass.
        """
        try:
            from docx import Document
            doc = Document(docx_path)
            full_text = "\n".join(
                para.text for para in doc.paragraphs if para.text.strip()
            )
            logger.info(f"Parsed DOCX: {docx_path} ({len(full_text)} chars)")
            return self.parse_text(full_text)
        except ImportError:
            logger.error("python-docx not installed. Run: pip install python-docx")
            raise
        except Exception as e:
            logger.error(f"Failed to parse DOCX {docx_path}: {e}")
            raise

    def parse_file(self, file_path: str) -> JobRequirements:
        """
        Parse a JD from a file (auto-detects .docx vs .txt).

        Args:
            file_path: Path to JD file.

        Returns:
            JobRequirements dataclass.
        """
        path = Path(file_path)
        if path.suffix.lower() == ".docx":
            return self.parse_docx(file_path)
        elif path.suffix.lower() in [".txt", ".md"]:
            text = path.read_text(encoding="utf-8")
            return self.parse_text(text)
        else:
            logger.error(f"Unsupported file format: {path.suffix}")
            raise ValueError(f"Unsupported JD format: {path.suffix}")

    def parse_text(self, text: str) -> JobRequirements:
        """
        Parse a raw text Job Description string.

        Args:
            text: Full JD text content.

        Returns:
            JobRequirements dataclass.
        """
        req = JobRequirements()
        req.raw_text = text
        text_lower = text.lower()

        # 1. Extract job title
        req.title = self._extract_title(text)
        logger.debug(f"Title extracted: {req.title}")

        # 2. Extract experience range
        min_exp, max_exp = extract_years_from_text(text)
        cfg_exp = self.config.get("experience_fit", {})
        req.min_experience = min_exp if min_exp is not None else cfg_exp.get("default_min_exp", 3)
        req.max_experience = max_exp if max_exp is not None else cfg_exp.get("default_max_exp", 8)
        logger.debug(f"Experience: {req.min_experience}-{req.max_experience} years")

        # 3. Extract skills
        req.required_skills, req.preferred_skills = self._extract_skills(text)
        logger.debug(f"Required skills: {req.required_skills[:10]}")
        logger.debug(f"Preferred skills: {req.preferred_skills[:10]}")

        # 4. Extract education
        req.education_level, req.education_field = self._extract_education(text)
        logger.debug(f"Education: {req.education_level} in {req.education_field}")

        # 5. Extract certifications
        req.certifications = self._extract_certifications(text)
        logger.debug(f"Certifications: {req.certifications}")

        # 6. Extract work mode
        req.work_mode = self._extract_work_mode(text_lower)
        logger.debug(f"Work mode: {req.work_mode}")

        # 7. Extract location
        req.location = self._extract_location(text)
        logger.debug(f"Location: {req.location}")

        # 8. Extract industry
        req.industry = self._extract_industry(text_lower)

        # 9. Build embedding text (rich representation for semantic matching)
        req.jd_embedding_text = self._build_embedding_text(req)

        logger.info(
            f"JD Parsed → Title: '{req.title}' | "
            f"Skills: {len(req.required_skills)} required, {len(req.preferred_skills)} preferred | "
            f"Exp: {req.min_experience}-{req.max_experience}yr"
        )
        return req

    # ------------------------------------------------------------------
    # Private extraction methods
    # ------------------------------------------------------------------

    def _extract_title(self, text: str) -> str:
        """Extract the job title from the JD text."""
        lines = [l.strip() for l in text.split("\n") if l.strip()]

        # First non-empty line is often the title
        if lines:
            first_line = lines[0]
            if len(first_line) < 100 and len(first_line) > 3:
                return first_line

        # Regex patterns for common title indicators
        title_patterns = [
            r"(?:position|role|job\s+title|title)\s*[:\-–]\s*(.+)",
            r"(?:we\s+are\s+hiring|looking\s+for)\s+(?:a|an)\s+(.+?)(?:\.|,|\n)",
            r"(?:hiring|vacancy)\s+(?:for\s+)?(?:a|an)?\s*(.+?)(?:\.|,|\n)",
        ]
        for pattern in title_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                title = match.group(1).strip()
                if 3 < len(title) < 80:
                    return title

        # Common AI/ML role titles to look for
        common_titles = [
            "AI Engineer", "ML Engineer", "Machine Learning Engineer",
            "Data Scientist", "Deep Learning Engineer", "NLP Engineer",
            "Computer Vision Engineer", "MLOps Engineer", "AI Research Engineer",
            "Data Engineer", "Software Engineer", "Backend Engineer",
            "Full Stack Engineer", "Product Manager", "Data Analyst"
        ]
        for title in common_titles:
            if title.lower() in text.lower():
                return title

        return "AI Engineer"  # Default

    def _extract_skills(self, text: str) -> tuple:
        """
        Extract required and preferred skills from JD text.

        Returns:
            Tuple of (required_skills, preferred_skills) lists.
        """
        text_lower = text.lower()

        # Find all skills from taxonomy in the text
        found_skills = []
        for skill_name in SKILL_TO_FAMILY.keys():
            # Use word boundary matching
            pattern = r'\b' + re.escape(skill_name) + r'\b'
            if re.search(pattern, text_lower):
                canonical = SKILL_TO_FAMILY[skill_name]
                if canonical not in found_skills:
                    found_skills.append(canonical)

        # Try to classify into required vs preferred based on context
        required_skills = []
        preferred_skills = []

        # Check if any section headers exist to guide classification
        has_required_section = any(
            re.search(p, text_lower) for p in self.REQUIRED_SECTION_PATTERNS
        )
        has_preferred_section = any(
            re.search(p, text_lower) for p in self.PREFERRED_SECTION_PATTERNS
        )

        if not has_required_section and not has_preferred_section:
            # No sections — treat all skills as required
            required_skills = found_skills[:15]  # Cap at 15
            preferred_skills = found_skills[15:]
        else:
            # Split text into sections and classify skills
            sections = self._split_into_sections(text_lower)
            for section_type, section_text in sections:
                section_skills = [
                    s for s in found_skills
                    if re.search(r'\b' + re.escape(s) + r'\b', section_text)
                ]
                if section_type == "required":
                    required_skills.extend(section_skills)
                elif section_type == "preferred":
                    preferred_skills.extend(section_skills)
                else:
                    required_skills.extend(section_skills)

            # Deduplicate
            preferred_skills = [s for s in preferred_skills if s not in required_skills]

        # Expand with taxonomy
        required_skills = list(dict.fromkeys(required_skills))  # dedupe preserving order
        preferred_skills = list(dict.fromkeys(preferred_skills))

        return required_skills, preferred_skills

    def _split_into_sections(self, text: str) -> list:
        """Split JD into labeled sections (required/preferred/general)."""
        sections = []
        current_type = "general"
        current_text = []

        for line in text.split("\n"):
            line = line.strip()
            if not line:
                continue

            is_required = any(re.search(p, line) for p in self.REQUIRED_SECTION_PATTERNS)
            is_preferred = any(re.search(p, line) for p in self.PREFERRED_SECTION_PATTERNS)

            if is_required:
                if current_text:
                    sections.append((current_type, " ".join(current_text)))
                current_type = "required"
                current_text = []
            elif is_preferred:
                if current_text:
                    sections.append((current_type, " ".join(current_text)))
                current_type = "preferred"
                current_text = []
            else:
                current_text.append(line)

        if current_text:
            sections.append((current_type, " ".join(current_text)))

        return sections

    def _extract_education(self, text: str) -> tuple:
        """Extract required degree level and field of study."""
        text_lower = text.lower()

        # Degree level
        edu_level = "bachelors"  # Default
        for pattern, level in self.EDUCATION_LEVEL_MAP.items():
            if re.search(pattern, text_lower):
                edu_level = level
                break

        # Field of study
        edu_field = "computer science"  # Default
        field_patterns = {
            "computer science": ["computer science", "cs", "cse"],
            "artificial intelligence": ["artificial intelligence", "ai", "machine learning"],
            "data science": ["data science", "data analytics"],
            "information technology": ["information technology", "it"],
            "electronics": ["electronics", "ece", "electrical"],
            "mathematics": ["mathematics", "math", "statistics"],
            "engineering": ["engineering"],
        }
        for field, keywords in field_patterns.items():
            if any(kw in text_lower for kw in keywords):
                edu_field = field
                break

        return edu_level, edu_field

    def _extract_certifications(self, text: str) -> List[str]:
        """Extract mentioned certifications from JD text."""
        text_lower = text.lower()
        found = []
        for kw in self.CERTIFICATION_KEYWORDS:
            if kw in text_lower:
                found.append(kw)
        return list(dict.fromkeys(found))  # Deduplicate

    def _extract_work_mode(self, text_lower: str) -> str:
        """Extract work mode preference from JD."""
        for pattern, mode in self.WORK_MODE_MAP.items():
            if re.search(pattern, text_lower):
                return mode
        return "hybrid"  # Default

    def _extract_location(self, text: str) -> str:
        """Extract location using spaCy NER (degrades to empty string)."""
        nlp = self._load_spacy()
        if not nlp:
            # Fallback: look for common Indian city names
            cities = [
                "Bangalore", "Mumbai", "Delhi", "Hyderabad", "Chennai",
                "Pune", "Kolkata", "Gurgaon", "Noida", "India"
            ]
            for city in cities:
                if city.lower() in text.lower():
                    return city
            return ""

        doc = nlp(text[:2000])  # Only parse first 2000 chars for speed
        locations = [ent.text for ent in doc.ents if ent.label_ in ["GPE", "LOC"]]
        return locations[0] if locations else ""

    def _extract_industry(self, text_lower: str) -> str:
        """Extract target industry from JD."""
        industry_map = {
            "Technology": ["software", "tech", "saas", "product", "startup"],
            "Finance": ["fintech", "banking", "finance", "insurance"],
            "Healthcare": ["health", "medical", "pharma", "biotech"],
            "E-commerce": ["ecommerce", "e-commerce", "retail", "marketplace"],
            "AI/ML": ["artificial intelligence", "machine learning", "deep learning"],
        }
        for industry, keywords in industry_map.items():
            if any(kw in text_lower for kw in keywords):
                return industry
        return "Technology"

    def _build_embedding_text(self, req: JobRequirements) -> str:
        """
        Build a rich text representation of the JD for semantic embedding.
        Includes title + all skills (expanded) + key requirements.

        Args:
            req: Parsed JobRequirements.

        Returns:
            Text string for sentence transformer encoding.
        """
        all_skills = req.required_skills + req.preferred_skills
        expanded = expand_skills(all_skills)

        parts = [
            req.title,
            f"experience {req.min_experience} to {req.max_experience} years",
            f"education {req.education_level} {req.education_field}",
            f"industry {req.industry}",
            " ".join(expanded),
            " ".join(req.certifications),
        ]
        return clean_text(" ".join(filter(None, parts)))
