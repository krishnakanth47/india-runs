"""
TalentRank AI — Behavioral Intelligence Engine
================================================
Processes all 23 Redrob platform behavioral signals into a behavioral score.
Each signal is normalized independently before weighted combination.
"""
from dataclasses import dataclass, field
from typing import Dict, Any

from utils.logger import get_logger
from utils.helpers import load_config, parse_date, months_between, today
from utils.normalizer import MinMaxNormalizer

logger = get_logger(__name__)


@dataclass
class BehaviorScoreBreakdown:
    """Detailed behavioral score breakdown for explainability."""
    total: float = 0.0
    open_to_work_score: float = 0.0
    response_rate_score: float = 0.0
    interview_completion_score: float = 0.0
    offer_acceptance_score: float = 0.0
    notice_period_score: float = 0.0
    github_score: float = 0.0
    profile_completeness_score: float = 0.0
    saved_by_recruiters_score: float = 0.0
    # Raw values for explainability
    open_to_work: bool = False
    recruiter_response_rate: float = 0.0
    interview_completion_rate: float = 0.0
    offer_acceptance_rate: float = 0.0
    notice_period_days: int = 0
    github_activity_score: float = 0.0
    profile_completeness: float = 0.0
    saved_by_recruiters_30d: int = 0
    verified_email: bool = False
    verified_phone: bool = False
    linkedin_connected: bool = False
    details: Dict[str, Any] = field(default_factory=dict)


class BehavioralEngine:
    """
    Computes a behavioral suitability score from Redrob platform signals.

    The behavioral score captures factors that traditional ATS systems ignore:
    - Is the candidate actively looking?
    - How responsive are they to recruiters?
    - Do they show up for interviews?
    - How quickly can they join?
    - Do they contribute to open source?

    All signals are normalized to [0, 1] before weighted combination.
    """

    def __init__(self, config_path: str = "config/config.yaml"):
        self.config = load_config(config_path)
        self.behavior_cfg = self.config.get("behavior", {})
        self.weights = self.behavior_cfg.get("weights", {
            "open_to_work": 0.15,
            "recruiter_response_rate": 0.20,
            "interview_completion_rate": 0.15,
            "offer_acceptance_rate": 0.10,
            "notice_period": 0.10,
            "github_activity": 0.15,
            "profile_completeness": 0.10,
            "saved_by_recruiters": 0.05,
        })
        self.notice_ideal = self.behavior_cfg.get("notice_period_ideal_days", 30)
        self.notice_max = self.behavior_cfg.get("notice_period_max_days", 180)
        self.github_unknown_score = self.behavior_cfg.get("github_unknown_score", 0.30)
        self.offer_unknown_score = self.behavior_cfg.get("offer_acceptance_unknown", 0.50)

    def analyze(self, candidate: Dict[str, Any]) -> BehaviorScoreBreakdown:
        """
        Compute behavioral score from Redrob signals.

        Args:
            candidate: Candidate profile dictionary with redrob_signals.

        Returns:
            BehaviorScoreBreakdown with total score and all sub-scores.
        """
        signals = candidate.get("redrob_signals", {})
        breakdown = BehaviorScoreBreakdown()

        if not signals:
            logger.debug(f"{candidate.get('candidate_id')}: No Redrob signals found.")
            breakdown.total = 0.30  # Default low score
            return breakdown

        # --- Extract raw values ---
        breakdown.open_to_work = signals.get("open_to_work_flag", False)
        breakdown.recruiter_response_rate = float(signals.get("recruiter_response_rate", 0.0))
        breakdown.interview_completion_rate = float(signals.get("interview_completion_rate", 0.0))
        breakdown.offer_acceptance_rate = float(signals.get("offer_acceptance_rate", -1))
        breakdown.notice_period_days = int(signals.get("notice_period_days", 90))
        breakdown.github_activity_score = float(signals.get("github_activity_score", -1))
        breakdown.profile_completeness = float(signals.get("profile_completeness_score", 0))
        breakdown.saved_by_recruiters_30d = int(signals.get("saved_by_recruiters_30d", 0))
        breakdown.verified_email = bool(signals.get("verified_email", False))
        breakdown.verified_phone = bool(signals.get("verified_phone", False))
        breakdown.linkedin_connected = bool(signals.get("linkedin_connected", False))

        # --- Normalize each signal ---
        breakdown.open_to_work_score = 1.0 if breakdown.open_to_work else 0.40

        breakdown.response_rate_score = MinMaxNormalizer.clamp(
            breakdown.recruiter_response_rate
        )

        breakdown.interview_completion_score = MinMaxNormalizer.clamp(
            breakdown.interview_completion_rate
        )

        # offer_acceptance_rate: -1 means no history → neutral
        oa = breakdown.offer_acceptance_rate
        breakdown.offer_acceptance_score = (
            self.offer_unknown_score if oa < 0
            else MinMaxNormalizer.clamp(oa)
        )

        # Notice period: lower is better (ideal = 30 days, max = 180 days)
        nd = breakdown.notice_period_days
        if nd <= self.notice_ideal:
            breakdown.notice_period_score = 1.0
        elif nd >= self.notice_max:
            breakdown.notice_period_score = 0.05
        else:
            # Linear decay
            breakdown.notice_period_score = MinMaxNormalizer.clamp(
                1.0 - (nd - self.notice_ideal) / (self.notice_max - self.notice_ideal)
            )

        # GitHub activity: -1 = no account linked → low score
        gh = breakdown.github_activity_score
        if gh < 0:
            breakdown.github_score = self.github_unknown_score
        else:
            breakdown.github_score = MinMaxNormalizer.clamp(gh / 100.0)

        # Profile completeness: 0-100 → 0-1
        breakdown.profile_completeness_score = MinMaxNormalizer.clamp(
            breakdown.profile_completeness / 100.0
        )

        # Saved by recruiters: log-normalized (right-skewed)
        breakdown.saved_by_recruiters_score = MinMaxNormalizer.log_normalize(
            breakdown.saved_by_recruiters_30d, scale=20
        )

        # --- Bonus for verified profiles ---
        verification_bonus = 0.0
        if breakdown.verified_email:
            verification_bonus += 0.02
        if breakdown.verified_phone:
            verification_bonus += 0.02
        if breakdown.linkedin_connected:
            verification_bonus += 0.01

        # --- Recency penalty (if profile not recently active) ---
        last_active = parse_date(signals.get("last_active_date"))
        recency_penalty = 0.0
        if last_active:
            months_inactive = months_between(last_active, today())
            if months_inactive > 12:
                recency_penalty = min(0.10, (months_inactive - 12) * 0.01)

        # --- Weighted combination ---
        weighted_sum = (
            self.weights.get("open_to_work", 0.15) * breakdown.open_to_work_score
            + self.weights.get("recruiter_response_rate", 0.20) * breakdown.response_rate_score
            + self.weights.get("interview_completion_rate", 0.15) * breakdown.interview_completion_score
            + self.weights.get("offer_acceptance_rate", 0.10) * breakdown.offer_acceptance_score
            + self.weights.get("notice_period", 0.10) * breakdown.notice_period_score
            + self.weights.get("github_activity", 0.15) * breakdown.github_score
            + self.weights.get("profile_completeness", 0.10) * breakdown.profile_completeness_score
            + self.weights.get("saved_by_recruiters", 0.05) * breakdown.saved_by_recruiters_score
        )

        breakdown.total = MinMaxNormalizer.clamp(
            weighted_sum + verification_bonus - recency_penalty
        )

        breakdown.details = {
            "open_to_work_score": round(breakdown.open_to_work_score, 3),
            "response_rate_score": round(breakdown.response_rate_score, 3),
            "interview_completion_score": round(breakdown.interview_completion_score, 3),
            "offer_acceptance_score": round(breakdown.offer_acceptance_score, 3),
            "notice_period_score": round(breakdown.notice_period_score, 3),
            "github_score": round(breakdown.github_score, 3),
            "profile_completeness_score": round(breakdown.profile_completeness_score, 3),
            "verification_bonus": round(verification_bonus, 3),
            "recency_penalty": round(recency_penalty, 3),
        }

        logger.debug(
            f"{candidate.get('candidate_id')}: behavior={breakdown.total:.3f} "
            f"[open={breakdown.open_to_work_score:.2f}, "
            f"resp={breakdown.response_rate_score:.2f}, "
            f"github={breakdown.github_score:.2f}, "
            f"notice={breakdown.notice_period_score:.2f}]"
        )
        return breakdown
