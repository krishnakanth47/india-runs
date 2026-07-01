"""
TalentRank AI — Education Intelligence Analyzer
=================================================
Scores candidate education based on degree level, field relevance,
institution tier, and relevant certifications.
"""
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional, Tuple

from utils.logger import get_logger
from utils.helpers import load_config
from utils.normalizer import MinMaxNormalizer

logger = get_logger(__name__)


@dataclass
class EducationScoreBreakdown:
    """Detailed breakdown of education and certification scores."""
    education_total: float = 0.0
    certification_total: float = 0.0
    degree_score: float = 0.0
    field_score: float = 0.0
    tier_score: float = 0.0
    highest_degree: str = ""
    relevant_field: bool = False
    best_tier: str = "unknown"
    cert_count: int = 0
    relevant_cert_count: int = 0
    details: Dict[str, Any] = field(default_factory=dict)


class EducationAnalyzer:
    """
    Evaluates candidate education quality and relevance.

    Dimensions:
        1. Degree Level: PhD > Masters > Bachelors > Diploma
        2. Field Relevance: CS/AI/ML/EE vs. unrelated fields
        3. Institution Tier: tier_1 (IIT/IISc) down to tier_4
        4. Certifications: Relevant industry certifications

    The final education_total is used in hybrid scoring with 5% weight.
    The certification_total is separately used with 5% weight.
    """

    def __init__(self, config_path: str = "config/config.yaml"):
        self.config = load_config(config_path)
        edu_cfg = self.config.get("education", {})

        self.tier_scores: Dict[str, float] = edu_cfg.get("tier_scores", {
            "tier_1": 1.0, "tier_2": 0.80, "tier_3": 0.60,
            "tier_4": 0.40, "unknown": 0.50
        })
        self.degree_scores: Dict[str, float] = {
            k.lower(): v for k, v in edu_cfg.get("degree_scores", {}).items()
        }
        self.relevant_fields: List[str] = [
            f.lower() for f in edu_cfg.get("relevant_fields", [
                "computer science", "artificial intelligence", "machine learning",
                "data science", "information technology", "software engineering",
                "electronics", "electrical engineering", "mathematics", "statistics"
            ])
        ]

    def analyze(
        self,
        candidate: Dict[str, Any],
        jd_education_level: str = "bachelors",
        jd_education_field: str = "computer science",
        jd_certifications: Optional[List[str]] = None,
    ) -> EducationScoreBreakdown:
        """
        Analyze candidate education and certifications.

        Args:
            candidate: Candidate profile dictionary.
            jd_education_level: Required education level from JD.
            jd_education_field: Required field of study from JD.
            jd_certifications: List of preferred certifications from JD.

        Returns:
            EducationScoreBreakdown with education and certification totals.
        """
        education = candidate.get("education", [])
        certifications = candidate.get("certifications", [])
        breakdown = EducationScoreBreakdown()

        # --- Education Scoring ---
        if education:
            degree_score, best_degree = self._score_degree_level(education, jd_education_level)
            field_score = self._score_field_relevance(education, jd_education_field)
            tier_score, best_tier = self._score_institution_tier(education)

            breakdown.degree_score = degree_score
            breakdown.field_score = field_score
            breakdown.tier_score = tier_score
            breakdown.highest_degree = best_degree
            breakdown.best_tier = best_tier
            breakdown.relevant_field = field_score >= 0.6

            # Weighted combination of education sub-scores
            breakdown.education_total = MinMaxNormalizer.clamp(
                0.35 * degree_score + 0.35 * field_score + 0.30 * tier_score
            )
        else:
            breakdown.education_total = 0.2  # Minimal score for no education listed

        # --- Certification Scoring ---
        breakdown.cert_count = len(certifications)
        cert_score, relevant_count = self._score_certifications(
            certifications, jd_certifications or []
        )
        breakdown.certification_total = cert_score
        breakdown.relevant_cert_count = relevant_count

        breakdown.details = {
            "degree_score": round(breakdown.degree_score, 3),
            "field_score": round(breakdown.field_score, 3),
            "tier_score": round(breakdown.tier_score, 3),
            "highest_degree": breakdown.highest_degree,
            "best_tier": breakdown.best_tier,
            "relevant_field": breakdown.relevant_field,
            "cert_count": breakdown.cert_count,
            "relevant_cert_count": breakdown.relevant_cert_count,
        }

        logger.debug(
            f"{candidate.get('candidate_id')}: "
            f"edu={breakdown.education_total:.3f}, "
            f"cert={breakdown.certification_total:.3f}, "
            f"degree={breakdown.highest_degree}, tier={breakdown.best_tier}"
        )
        return breakdown

    def _score_degree_level(
        self, education: List[Dict], jd_level: str
    ) -> Tuple[float, str]:
        """Score based on highest degree level vs. JD requirement."""
        best_score = 0.0
        best_degree = ""

        for edu in education:
            degree = edu.get("degree", "").lower().strip()
            # Try to match degree string to scoring table
            score = self._get_degree_score(degree)
            if score > best_score:
                best_score = score
                best_degree = edu.get("degree", "")

        # Bonus if candidate meets or exceeds JD requirement
        jd_score = self._get_degree_score(jd_level)
        if best_score >= jd_score:
            return MinMaxNormalizer.clamp(best_score + 0.05), best_degree
        else:
            # Slight penalty for not meeting JD requirement
            gap = jd_score - best_score
            return MinMaxNormalizer.clamp(best_score - 0.1 * gap), best_degree

    def _get_degree_score(self, degree: str) -> float:
        """Map degree string to a numeric score."""
        degree_lower = degree.lower().strip()
        # Direct match
        if degree_lower in self.degree_scores:
            return self.degree_scores[degree_lower]
        # Partial match
        for key, score in self.degree_scores.items():
            if key in degree_lower or degree_lower in key:
                return score
        return self.degree_scores.get("other", 0.50)

    def _score_field_relevance(
        self, education: List[Dict], jd_field: str
    ) -> float:
        """Score field of study relevance."""
        best_score = 0.0
        jd_field_lower = jd_field.lower()

        for edu in education:
            field = edu.get("field_of_study", "").lower()
            # Exact or partial match with relevant fields
            if field == jd_field_lower or jd_field_lower in field:
                best_score = max(best_score, 1.0)
            elif any(rel_field in field or field in rel_field for rel_field in self.relevant_fields):
                best_score = max(best_score, 0.75)
            elif field:
                best_score = max(best_score, 0.30)  # Unrelated but exists

        return MinMaxNormalizer.clamp(best_score)

    def _score_institution_tier(
        self, education: List[Dict]
    ) -> Tuple[float, str]:
        """Score institution prestige via tier."""
        best_score = 0.0
        best_tier = "unknown"

        for edu in education:
            tier = edu.get("tier", "unknown").lower()
            score = self.tier_scores.get(tier, self.tier_scores.get("unknown", 0.50))
            if score > best_score:
                best_score = score
                best_tier = tier

        return best_score, best_tier

    def _score_certifications(
        self, certifications: List[Dict], jd_certifications: List[str]
    ) -> Tuple[float, int]:
        """
        Score certifications based on count and JD relevance.

        Returns:
            Tuple of (score, relevant_count).
        """
        if not certifications:
            return 0.0, 0

        cert_names = [c.get("name", "").lower() for c in certifications]
        jd_certs_lower = [c.lower() for c in jd_certifications]

        # Count relevant certifications
        relevant_count = sum(
            1 for cert in cert_names
            if any(jd_cert in cert or cert in jd_cert for jd_cert in jd_certs_lower)
        ) if jd_certs_lower else 0

        # Base score from having any certifications
        base_score = MinMaxNormalizer.log_normalize(len(cert_names), scale=5)

        # Bonus for relevant certifications
        relevance_bonus = 0.0
        if jd_certs_lower:
            relevance_bonus = min(relevant_count * 0.15, 0.40)

        total = MinMaxNormalizer.clamp(base_score * 0.5 + relevance_bonus)
        return total, relevant_count
