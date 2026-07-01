"""
TalentRank AI — Career Intelligence Analyzer
==============================================
Evaluates career progression, stability, industry relevance, and leadership.
Generates a Career Score in [0, 1] with transparent sub-scores.
"""
import re
from dataclasses import dataclass, field
from datetime import date
from typing import List, Dict, Any, Optional, Tuple

from utils.logger import get_logger
from utils.helpers import load_config, parse_date, months_between, today
from utils.normalizer import MinMaxNormalizer

logger = get_logger(__name__)


@dataclass
class CareerScoreBreakdown:
    """Detailed breakdown of career score for explainability."""
    total: float = 0.0
    progression: float = 0.0
    stability: float = 0.0
    industry_relevance: float = 0.0
    leadership: float = 0.0
    gap_penalty: float = 0.0
    role_relevance: float = 0.0
    gap_months: int = 0
    job_count: int = 0
    has_leadership: bool = False
    career_span_years: float = 0.0
    details: Dict[str, Any] = field(default_factory=dict)


class CareerAnalyzer:
    """
    Analyzes a candidate's career history to assess professional growth.

    Dimensions:
        1. Progression: Seniority trajectory over time
        2. Stability: Average tenure, penalty for job hopping
        3. Industry Relevance: Time in relevant industries
        4. Leadership: Managerial/lead experience detected
        5. Gap Penalty: Employment gaps reduce score
        6. Role Relevance: Current/recent title alignment to JD
    """

    SENIORITY_KEYWORDS: Dict[str, int] = {
        "intern": 0, "trainee": 0, "apprentice": 0,
        "junior": 1, "associate": 2, "entry": 1,
        "analyst": 2, "engineer": 3, "developer": 3, "specialist": 3, "consultant": 3,
        "senior": 4, "sr.": 4,
        "lead": 5, "principal": 5, "staff": 5, "expert": 5,
        "manager": 6, "head": 7, "supervisor": 6,
        "director": 8, "vp": 9, "vice president": 9,
        "cto": 10, "ceo": 10, "chief": 9, "founder": 8, "co-founder": 8,
    }

    LEADERSHIP_KEYWORDS = {
        "manager", "lead", "head", "director", "vp", "chief", "cto", "ceo",
        "founder", "co-founder", "supervisor", "team lead", "tech lead",
        "engineering manager", "principal"
    }

    def __init__(self, config_path: str = "config/config.yaml"):
        self.config = load_config(config_path)
        self.career_cfg = self.config.get("career", {})
        self.seniority_levels = self.career_cfg.get(
            "seniority_levels", self.SENIORITY_KEYWORDS
        )
        self.gap_penalty_per_month = self.career_cfg.get("gap_penalty_per_month", 0.02)
        self.max_gap_penalty = self.career_cfg.get("max_gap_penalty", 0.30)
        self.stability_min_tenure = self.career_cfg.get("stability_min_tenure_months", 12)
        self.stability_penalty_per_hop = self.career_cfg.get("stability_penalty_per_hop", 0.05)

    def analyze(
        self,
        candidate: Dict[str, Any],
        jd_title: str = "AI Engineer",
        jd_industries: Optional[List[str]] = None,
    ) -> CareerScoreBreakdown:
        """
        Analyze a candidate's career and compute a comprehensive career score.

        Args:
            candidate: Candidate profile dictionary.
            jd_title: Target job title from JD for role relevance.
            jd_industries: List of relevant industries from JD.

        Returns:
            CareerScoreBreakdown with total score and sub-scores.
        """
        career_history = candidate.get("career_history", [])
        breakdown = CareerScoreBreakdown()
        breakdown.job_count = len(career_history)

        if not career_history:
            logger.debug(f"{candidate.get('candidate_id')}: No career history.")
            return breakdown

        # Sort by start_date descending (most recent first)
        sorted_history = self._sort_career(career_history)

        # 1. Compute career span
        breakdown.career_span_years = self._compute_career_span(sorted_history)

        # 2. Progression score
        breakdown.progression = self._compute_progression(sorted_history)

        # 3. Stability score
        breakdown.stability = self._compute_stability(sorted_history)

        # 4. Industry relevance
        breakdown.industry_relevance = self._compute_industry_relevance(
            sorted_history, jd_industries or ["Technology", "AI/ML", "IT Services"]
        )

        # 5. Leadership score
        breakdown.leadership, breakdown.has_leadership = self._compute_leadership(sorted_history)

        # 6. Gap penalty
        breakdown.gap_penalty, breakdown.gap_months = self._compute_gap_penalty(sorted_history)

        # 7. Role relevance
        breakdown.role_relevance = self._compute_role_relevance(sorted_history, jd_title)

        # Weighted combination
        breakdown.total = self._combine_scores(breakdown)

        breakdown.details = {
            "progression": round(breakdown.progression, 3),
            "stability": round(breakdown.stability, 3),
            "industry_relevance": round(breakdown.industry_relevance, 3),
            "leadership": round(breakdown.leadership, 3),
            "gap_penalty": round(breakdown.gap_penalty, 3),
            "role_relevance": round(breakdown.role_relevance, 3),
            "gap_months": breakdown.gap_months,
            "career_span_years": round(breakdown.career_span_years, 1),
        }
        return breakdown

    def _sort_career(self, career_history: List[Dict]) -> List[Dict]:
        """Sort career history chronologically (oldest first)."""
        def key(job):
            d = parse_date(job.get("start_date"))
            return d or date(1970, 1, 1)
        return sorted(career_history, key=key)

    def _compute_career_span(self, sorted_history: List[Dict]) -> float:
        """Compute total career span in years."""
        if not sorted_history:
            return 0.0
        first_start = parse_date(sorted_history[0].get("start_date"))
        if not first_start:
            return 0.0
        return months_between(first_start, today()) / 12.0

    def _get_seniority_level(self, title: str) -> int:
        """Extract seniority level from job title."""
        title_lower = title.lower()
        max_level = 3  # Default: engineer/developer level
        for keyword, level in self.SENIORITY_KEYWORDS.items():
            if keyword in title_lower:
                max_level = max(max_level, level)
        return max_level

    def _compute_progression(self, sorted_history: List[Dict]) -> float:
        """
        Score career progression based on seniority trajectory.
        Rewards candidates who show upward movement over time.
        """
        if len(sorted_history) < 2:
            # Single job — score based on current seniority level
            level = self._get_seniority_level(sorted_history[0].get("title", ""))
            return MinMaxNormalizer.normalize(level, 0, 10)

        levels = [self._get_seniority_level(j.get("title", "")) for j in sorted_history]
        current_level = levels[-1]

        # Count positive transitions
        positive_transitions = sum(
            1 for i in range(1, len(levels)) if levels[i] >= levels[i - 1]
        )
        progression_ratio = positive_transitions / max(len(levels) - 1, 1)

        # Combine current level + progression ratio
        level_score = MinMaxNormalizer.normalize(current_level, 0, 10)
        combined = 0.5 * level_score + 0.5 * progression_ratio
        return MinMaxNormalizer.clamp(combined)

    def _compute_stability(self, sorted_history: List[Dict]) -> float:
        """
        Score employment stability. Penalizes frequent job changes < 12 months.
        """
        if not sorted_history:
            return 0.5

        tenures = [j.get("duration_months", 0) for j in sorted_history]
        hops = sum(1 for t in tenures if 0 < t < self.stability_min_tenure)
        hop_penalty = hops * self.stability_penalty_per_hop

        avg_tenure = sum(tenures) / len(tenures) if tenures else 0
        # Ideal average tenure: 24+ months
        tenure_score = MinMaxNormalizer.normalize(avg_tenure, 0, 36)

        stability = tenure_score - hop_penalty
        return MinMaxNormalizer.clamp(stability)

    def _compute_industry_relevance(
        self, sorted_history: List[Dict], relevant_industries: List[str]
    ) -> float:
        """
        Score how much time was spent in industries relevant to the JD.
        """
        relevant_keywords = [i.lower() for i in relevant_industries]
        relevant_keywords.extend(["technology", "software", "it services", "ai", "ml", "data"])

        total_months = 0
        relevant_months = 0

        for job in sorted_history:
            months = max(job.get("duration_months", 0), 0)
            total_months += months
            industry = job.get("industry", "").lower()
            description = job.get("description", "").lower()
            if any(kw in industry or kw in description for kw in relevant_keywords):
                relevant_months += months

        if total_months == 0:
            return 0.5
        return MinMaxNormalizer.clamp(relevant_months / total_months)

    def _compute_leadership(self, sorted_history: List[Dict]) -> Tuple[float, bool]:
        """
        Detect and score leadership/management experience.
        """
        has_leadership = False
        leadership_months = 0

        for job in sorted_history:
            title_lower = job.get("title", "").lower()
            desc_lower = job.get("description", "").lower()
            if any(kw in title_lower or kw in desc_lower for kw in self.LEADERSHIP_KEYWORDS):
                has_leadership = True
                leadership_months += job.get("duration_months", 0)

        if not has_leadership:
            return 0.2, False  # Small base score for non-leaders

        leadership_score = MinMaxNormalizer.normalize(leadership_months, 0, 48)
        return MinMaxNormalizer.clamp(0.3 + 0.7 * leadership_score), True

    def _compute_gap_penalty(self, sorted_history: List[Dict]) -> Tuple[float, int]:
        """
        Compute employment gap penalty.
        Returns (gap_score, total_gap_months).
        gap_score = 1.0 - penalty (so higher = better).
        """
        if len(sorted_history) < 2:
            return 1.0, 0

        total_gap_months = 0
        for i in range(len(sorted_history) - 1):
            current_end = parse_date(sorted_history[i].get("end_date"))
            next_start = parse_date(sorted_history[i + 1].get("start_date"))

            if current_end and next_start and next_start > current_end:
                gap = months_between(current_end, next_start)
                if gap > 1:  # Allow 1-month grace period
                    total_gap_months += gap - 1

        penalty = min(
            total_gap_months * self.gap_penalty_per_month,
            self.max_gap_penalty
        )
        return MinMaxNormalizer.clamp(1.0 - penalty), total_gap_months

    def _compute_role_relevance(self, sorted_history: List[Dict], jd_title: str) -> float:
        """
        Score how relevant recent roles are to the JD title.
        Uses keyword overlap between JD title and candidate titles.
        """
        jd_words = set(jd_title.lower().split())
        # Remove common stop words
        jd_words -= {"engineer", "the", "a", "an", "and", "or", "for"}

        scores = []
        # Weight more recent roles higher
        weights = [1.0, 0.8, 0.6, 0.4, 0.3]

        for i, job in enumerate(reversed(sorted_history[:5])):
            title_lower = job.get("title", "").lower()
            title_words = set(title_lower.split())
            overlap = len(jd_words & title_words)
            score = MinMaxNormalizer.normalize(overlap, 0, max(len(jd_words), 1))
            weight = weights[i] if i < len(weights) else 0.2
            scores.append(score * weight)

        if not scores:
            return 0.3
        total_weight = sum(weights[:len(scores)])
        return MinMaxNormalizer.clamp(sum(scores) / total_weight)

    def _combine_scores(self, b: CareerScoreBreakdown) -> float:
        """Combine sub-scores into a final career score."""
        total = (
            0.25 * b.progression
            + 0.20 * b.stability
            + 0.20 * b.industry_relevance
            + 0.15 * b.leadership
            + 0.10 * b.gap_penalty
            + 0.10 * b.role_relevance
        )
        return MinMaxNormalizer.clamp(total)
