"""
TalentRank AI — Experience Intelligence Analyzer
==================================================
Scores how well a candidate's years of experience aligns with JD requirements.
Uses bell-curve scoring: perfect match = 1.0, over/under = graduated penalty.
"""
from dataclasses import dataclass
from typing import Dict, Any, Optional

from utils.logger import get_logger
from utils.helpers import load_config
from utils.normalizer import MinMaxNormalizer

logger = get_logger(__name__)


@dataclass
class ExperienceScoreBreakdown:
    """Detailed breakdown of experience score."""
    total: float = 0.0
    years: float = 0.0
    alignment: str = "unknown"   # perfect | over | under | slightly_over
    min_required: float = 0.0
    max_required: float = 0.0


class ExperienceAnalyzer:
    """
    Scores candidate experience fit against JD experience requirements.

    Scoring philosophy:
        - Perfect fit (within range): 1.0
        - Slight over (< 5yr over max): gradual decay to 0.85
        - Moderately over (5-10yr over): decay from 0.85 to 0.70
        - Significantly over (>10yr): score 0.60 (overqualified risk)
        - Under (below min): proportional penalty, floored at 0.10
    """

    def __init__(self, config_path: str = "config/config.yaml"):
        self.config = load_config(config_path)
        self.exp_cfg = self.config.get("experience_fit", {})

        self.over_penalty_start = self.exp_cfg.get("over_experience_penalty_start", 5)
        self.over_max_penalty = self.exp_cfg.get("over_experience_max_penalty", 0.4)
        self.under_decay = self.exp_cfg.get("under_experience_decay", 0.08)
        self.default_min = self.exp_cfg.get("default_min_exp", 3)
        self.default_max = self.exp_cfg.get("default_max_exp", 8)

    def analyze(
        self,
        candidate: Dict[str, Any],
        min_exp: Optional[float] = None,
        max_exp: Optional[float] = None,
    ) -> ExperienceScoreBreakdown:
        """
        Compute experience alignment score.

        Args:
            candidate: Candidate profile dictionary.
            min_exp: Minimum required years from JD.
            max_exp: Maximum required years from JD.

        Returns:
            ExperienceScoreBreakdown with total score and alignment label.
        """
        min_exp = min_exp if min_exp is not None else self.default_min
        max_exp = max_exp if max_exp is not None else self.default_max

        profile = candidate.get("profile", {})
        years = float(profile.get("years_of_experience", 0))

        breakdown = ExperienceScoreBreakdown(
            years=years,
            min_required=min_exp,
            max_required=max_exp,
        )

        score, alignment = self._compute_score(years, min_exp, max_exp)
        breakdown.total = score
        breakdown.alignment = alignment

        logger.debug(
            f"{candidate.get('candidate_id')}: "
            f"exp={years}yr, range=[{min_exp}-{max_exp}], "
            f"score={score:.3f}, alignment={alignment}"
        )
        return breakdown

    def _compute_score(
        self, years: float, min_exp: float, max_exp: float
    ) -> tuple:
        """
        Core experience scoring function.

        Args:
            years: Candidate's years of experience.
            min_exp: JD minimum required years.
            max_exp: JD maximum required years.

        Returns:
            Tuple of (score: float, alignment: str).
        """
        if max_exp < min_exp:
            max_exp = min_exp + 3  # Safety fallback

        # Perfect fit — within range
        if min_exp <= years <= max_exp:
            return 1.0, "perfect"

        # Underqualified
        if years < min_exp:
            deficit = min_exp - years
            penalty = deficit * self.under_decay
            score = MinMaxNormalizer.clamp(1.0 - penalty, low=0.10)
            alignment = "under"
            return score, alignment

        # Overqualified
        over_amount = years - max_exp

        if over_amount <= self.over_penalty_start:
            # Slight over — minimal penalty
            decay_rate = 0.03
            score = MinMaxNormalizer.clamp(1.0 - over_amount * decay_rate, low=0.85)
            alignment = "slightly_over"
        elif over_amount <= 2 * self.over_penalty_start:
            # Moderate over — steeper penalty
            base_score = 1.0 - self.over_penalty_start * 0.03
            extra_over = over_amount - self.over_penalty_start
            score = MinMaxNormalizer.clamp(base_score - extra_over * 0.03, low=0.70)
            alignment = "over"
        else:
            # Significantly overqualified
            score = MinMaxNormalizer.clamp(
                1.0 - self.over_max_penalty, low=0.50
            )
            alignment = "significantly_over"

        return score, alignment
