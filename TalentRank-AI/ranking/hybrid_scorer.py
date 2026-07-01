"""
TalentRank AI — Hybrid Scoring Engine
=======================================
Combines all module scores into a single weighted final score.
Weights are fully configurable via config.yaml.
Applies fraud multiplier as a post-processing step.
"""
from dataclasses import dataclass, field
from typing import Dict, Any, Optional

from utils.logger import get_logger
from utils.helpers import load_config
from utils.normalizer import MinMaxNormalizer

logger = get_logger(__name__)


@dataclass
class HybridScore:
    """
    Complete candidate scoring result combining all intelligence modules.

    Final Score = (
        0.35 × Semantic
      + 0.20 × Career
      + 0.15 × Experience
      + 0.15 × Behaviour
      + 0.05 × Education
      + 0.05 × Certification
      + 0.05 × Consistency
    ) × FraudMultiplier
    """
    candidate_id: str = ""
    final_score: float = 0.0

    # Module scores (all in [0, 1])
    semantic_score: float = 0.0
    career_score: float = 0.0
    experience_score: float = 0.0
    behavior_score: float = 0.0
    education_score: float = 0.0
    certification_score: float = 0.0
    consistency_score: float = 0.0
    fraud_multiplier: float = 1.0

    # Sub-breakdowns for explainability
    experience_years: float = 0.0
    experience_alignment: str = "unknown"
    notice_period_days: int = 0
    github_activity: float = 0.0
    recruiter_response_rate: float = 0.0
    open_to_work: bool = False
    has_leadership: bool = False
    fraud_flags: list = field(default_factory=list)
    consistency_issues: list = field(default_factory=list)

    # Weights snapshot used for this score
    weights_used: Dict[str, float] = field(default_factory=dict)


class HybridScorer:
    """
    Combines all intelligence module scores using configurable weighted fusion.

    Design principles:
        - All input scores must be in [0, 1]
        - Weights sum to 1.0 (validated on init)
        - Fraud multiplier is applied after weighted sum
        - Final score is clamped to [0, 1]
        - Deterministic given same inputs
    """

    def __init__(self, config_path: str = "config/config.yaml"):
        """
        Initialize with configurable weights from config.yaml.

        Args:
            config_path: Path to config.yaml.
        """
        self.config = load_config(config_path)
        weights_cfg = self.config.get("scoring_weights", {})

        self.weights = {
            "semantic": weights_cfg.get("semantic", 0.35),
            "career": weights_cfg.get("career", 0.20),
            "experience": weights_cfg.get("experience", 0.15),
            "behavior": weights_cfg.get("behavior", 0.15),
            "education": weights_cfg.get("education", 0.05),
            "certification": weights_cfg.get("certification", 0.05),
            "consistency": weights_cfg.get("consistency", 0.05),
        }

        # Validate weights sum to ~1.0
        total = sum(self.weights.values())
        if abs(total - 1.0) > 0.01:
            logger.warning(
                f"Scoring weights sum to {total:.3f} (expected 1.0). "
                f"Normalizing automatically."
            )
            self.weights = {k: v / total for k, v in self.weights.items()}

        logger.info(f"HybridScorer initialized with weights: {self.weights}")

    def score(
        self,
        candidate_id: str,
        semantic_score: float,
        career_score: float,
        experience_score: float,
        behavior_score: float,
        education_score: float,
        certification_score: float,
        consistency_score: float,
        fraud_multiplier: float = 1.0,
        # Extra context for explainability
        experience_years: float = 0.0,
        experience_alignment: str = "unknown",
        notice_period_days: int = 0,
        github_activity: float = 0.0,
        recruiter_response_rate: float = 0.0,
        open_to_work: bool = False,
        has_leadership: bool = False,
        fraud_flags: Optional[list] = None,
        consistency_issues: Optional[list] = None,
    ) -> HybridScore:
        """
        Compute the final hybrid score for a candidate.

        Args:
            candidate_id: Candidate ID string.
            semantic_score: Semantic similarity score [0, 1].
            career_score: Career intelligence score [0, 1].
            experience_score: Experience fit score [0, 1].
            behavior_score: Behavioral signals score [0, 1].
            education_score: Education quality score [0, 1].
            certification_score: Certification relevance score [0, 1].
            consistency_score: Profile consistency score [0, 1].
            fraud_multiplier: Fraud penalty multiplier [0, 1].
            ... (explainability context)

        Returns:
            HybridScore dataclass with final_score and all sub-scores.
        """
        # Clamp all inputs to [0, 1] for safety
        inputs = {
            "semantic": MinMaxNormalizer.clamp(semantic_score),
            "career": MinMaxNormalizer.clamp(career_score),
            "experience": MinMaxNormalizer.clamp(experience_score),
            "behavior": MinMaxNormalizer.clamp(behavior_score),
            "education": MinMaxNormalizer.clamp(education_score),
            "certification": MinMaxNormalizer.clamp(certification_score),
            "consistency": MinMaxNormalizer.clamp(consistency_score),
        }

        # Weighted sum
        weighted_sum = sum(
            self.weights[key] * inputs[key] for key in self.weights
        )

        # Apply fraud multiplier (0.0 = rejected, 1.0 = no penalty)
        fraud_mult = MinMaxNormalizer.clamp(fraud_multiplier)
        final = MinMaxNormalizer.clamp(weighted_sum * fraud_mult)

        result = HybridScore(
            candidate_id=candidate_id,
            final_score=final,
            semantic_score=inputs["semantic"],
            career_score=inputs["career"],
            experience_score=inputs["experience"],
            behavior_score=inputs["behavior"],
            education_score=inputs["education"],
            certification_score=inputs["certification"],
            consistency_score=inputs["consistency"],
            fraud_multiplier=fraud_mult,
            experience_years=experience_years,
            experience_alignment=experience_alignment,
            notice_period_days=notice_period_days,
            github_activity=github_activity,
            recruiter_response_rate=recruiter_response_rate,
            open_to_work=open_to_work,
            has_leadership=has_leadership,
            fraud_flags=fraud_flags or [],
            consistency_issues=consistency_issues or [],
            weights_used=dict(self.weights),
        )

        logger.debug(
            f"{candidate_id}: final={final:.4f} "
            f"[sem={inputs['semantic']:.3f}, car={inputs['career']:.3f}, "
            f"exp={inputs['experience']:.3f}, beh={inputs['behavior']:.3f}, "
            f"edu={inputs['education']:.3f}, cert={inputs['certification']:.3f}, "
            f"con={inputs['consistency']:.3f}, fraud={fraud_mult:.3f}]"
        )
        return result

    def score_from_candidate(
        self,
        candidate: Dict[str, Any],
        semantic_score: float,
        career_breakdown,
        experience_breakdown,
        behavior_breakdown,
        education_breakdown,
        consistency_breakdown,
        fraud_result,
    ) -> HybridScore:
        """
        Convenience method that unpacks all module breakdowns and computes final score.

        Args:
            candidate: Candidate profile dictionary.
            semantic_score: Pre-computed semantic similarity score.
            career_breakdown: CareerScoreBreakdown instance.
            experience_breakdown: ExperienceScoreBreakdown instance.
            behavior_breakdown: BehaviorScoreBreakdown instance.
            education_breakdown: EducationScoreBreakdown instance.
            consistency_breakdown: ConsistencyScoreBreakdown instance.
            fraud_result: FraudDetectionResult instance.

        Returns:
            HybridScore with all sub-scores populated.
        """
        # Rejected candidates get 0.0 score
        if fraud_result.is_rejected:
            return HybridScore(
                candidate_id=candidate.get("candidate_id", ""),
                final_score=0.0,
                fraud_multiplier=0.0,
                fraud_flags=fraud_result.flags,
            )

        return self.score(
            candidate_id=candidate.get("candidate_id", ""),
            semantic_score=semantic_score,
            career_score=career_breakdown.total,
            experience_score=experience_breakdown.total,
            behavior_score=behavior_breakdown.total,
            education_score=education_breakdown.education_total,
            certification_score=education_breakdown.certification_total,
            consistency_score=consistency_breakdown.total,
            fraud_multiplier=fraud_result.multiplier,
            # Explainability context
            experience_years=experience_breakdown.years,
            experience_alignment=experience_breakdown.alignment,
            notice_period_days=behavior_breakdown.notice_period_days,
            github_activity=behavior_breakdown.github_activity_score,
            recruiter_response_rate=behavior_breakdown.recruiter_response_rate,
            open_to_work=behavior_breakdown.open_to_work,
            has_leadership=career_breakdown.has_leadership,
            fraud_flags=fraud_result.flags,
            consistency_issues=consistency_breakdown.issues,
        )
