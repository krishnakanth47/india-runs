"""
TalentRank AI — Explainable AI Engine
=======================================
Generates transparent, recruiter-friendly explanations for every ranking.
Uses deterministic rule-based templates — no LLMs, no internet required.
Each explanation references specific scores and numbers for transparency.
"""
from typing import List, Optional, Dict, Any

from utils.logger import get_logger
from utils.helpers import load_config
from ranking.hybrid_scorer import HybridScore

logger = get_logger(__name__)


class ExplanationEngine:
    """
    Template-based deterministic explanation generator.

    Generates human-readable reasoning text for each ranked candidate
    based on their score breakdown, skills, and profile details.

    Principles:
        - No LLMs or generative AI
        - All text is constructed from pre-written templates
        - References actual numbers (years, scores, days)
        - Highlights top strengths and key concerns
        - Max ~300 characters to fit CSV column comfortably
    """

    # Semantic score labels
    SEMANTIC_LABELS = {
        (0.80, 1.01): "Excellent semantic match",
        (0.60, 0.80): "Strong semantic match",
        (0.40, 0.60): "Good semantic match",
        (0.20, 0.40): "Partial semantic match",
        (0.00, 0.20): "Weak semantic match",
    }

    # Experience alignment descriptions
    EXP_ALIGNMENT_LABELS = {
        "perfect": "ideal experience range",
        "slightly_over": "slightly more experience than required",
        "over": "more experience than required",
        "significantly_over": "significantly overqualified",
        "under": "below required experience",
        "unknown": "experience unspecified",
    }

    # GitHub activity labels
    GITHUB_LABELS = {
        (0.70, 1.01): "very high GitHub activity",
        (0.40, 0.70): "active GitHub contributor",
        (0.10, 0.40): "some GitHub activity",
        (-0.01, 0.10): "minimal GitHub presence",
    }

    def __init__(self, config_path: str = "config/config.yaml"):
        self.config = load_config(config_path)

    def generate(
        self,
        hybrid_score: HybridScore,
        candidate: Dict[str, Any],
        jd_title: str = "AI Engineer",
        jd_required_skills: Optional[List[str]] = None,
    ) -> str:
        """
        Generate a recruiter-friendly explanation for a candidate's ranking.

        Args:
            hybrid_score: HybridScore with all sub-scores and context.
            candidate: Full candidate profile dictionary.
            jd_title: Job title from the JD.
            jd_required_skills: List of required skills from JD.

        Returns:
            Explanation string (max ~300 chars).
        """
        parts: List[str] = []

        # 1. Semantic match strength
        sem_label = self._get_label(hybrid_score.semantic_score, self.SEMANTIC_LABELS)
        parts.append(f"{sem_label} with {jd_title} role.")

        # 2. Experience summary
        exp_years = hybrid_score.experience_years
        exp_align = self.EXP_ALIGNMENT_LABELS.get(
            hybrid_score.experience_alignment, "experience noted"
        )
        parts.append(f"{exp_years:.1f} yrs experience ({exp_align}).")

        # 3. Top matched skills
        skills_text = self._get_top_skills_text(candidate, jd_required_skills or [])
        if skills_text:
            parts.append(f"Skills: {skills_text}.")

        # 4. Behavioral highlights
        behavior_highlights = self._get_behavior_highlights(hybrid_score)
        if behavior_highlights:
            parts.append(behavior_highlights)

        # 5. Leadership / career note
        if hybrid_score.has_leadership:
            parts.append("Has leadership experience.")

        # 6. Education note
        if hybrid_score.education_score >= 0.80:
            parts.append("Strong educational background.")
        elif hybrid_score.education_score >= 0.60:
            parts.append("Relevant educational background.")

        # 7. Concerns / issues
        concerns = self._get_concerns(hybrid_score)
        if concerns:
            parts.append(f"Note: {concerns}")

        explanation = " ".join(parts)
        # Truncate to 350 chars to be safe for CSV
        if len(explanation) > 350:
            explanation = explanation[:347] + "..."

        return explanation

    def _get_label(self, score: float, label_map: Dict[tuple, str]) -> str:
        """Map a score to a descriptive label."""
        for (low, high), label in label_map.items():
            if low <= score < high:
                return label
        return "Match noted"

    def _get_top_skills_text(
        self,
        candidate: Dict[str, Any],
        jd_required_skills: List[str],
    ) -> str:
        """
        Build a text snippet of the candidate's top 3 relevant skills.
        Prioritizes skills that match JD requirements.
        """
        skills = candidate.get("skills", [])
        if not skills:
            return ""

        # Sort by: proficiency level, then endorsements
        proficiency_order = {"expert": 4, "advanced": 3, "intermediate": 2, "beginner": 1}
        sorted_skills = sorted(
            skills,
            key=lambda s: (
                proficiency_order.get(s.get("proficiency", ""), 0),
                s.get("endorsements", 0)
            ),
            reverse=True
        )

        # Try to pick JD-relevant ones first
        jd_skills_lower = {s.lower() for s in jd_required_skills}
        relevant = [
            s for s in sorted_skills
            if s.get("name", "").lower() in jd_skills_lower
        ][:3]

        if len(relevant) < 3:
            # Fill with top general skills
            others = [s for s in sorted_skills if s not in relevant]
            relevant.extend(others[:3 - len(relevant)])

        top_3 = [s.get("name", "") for s in relevant if s.get("name")][:3]
        return ", ".join(top_3) if top_3 else ""

    def _get_behavior_highlights(self, score: HybridScore) -> str:
        """Build behavioral highlights text."""
        highlights = []

        if score.open_to_work:
            highlights.append("actively looking")

        resp = score.recruiter_response_rate
        if resp >= 0.70:
            highlights.append(f"high response rate ({resp:.0%})")
        elif resp >= 0.40:
            highlights.append(f"moderate response rate ({resp:.0%})")

        github = score.github_activity
        gh_label = self._get_label(
            github / 100.0 if github > 1 else github,
            self.GITHUB_LABELS
        )
        if github > 10:
            highlights.append(gh_label)

        notice = score.notice_period_days
        if notice <= 15:
            highlights.append(f"available immediately ({notice}d notice)")
        elif notice <= 30:
            highlights.append(f"{notice}d notice period")
        elif notice > 90:
            highlights.append(f"long notice ({notice}d)")

        return "; ".join(highlights).capitalize() + "." if highlights else ""

    def _get_concerns(self, score: HybridScore) -> str:
        """Summarize key concerns for the recruiter."""
        concerns = []

        if score.fraud_flags:
            concerns.append("profile anomalies detected")

        if score.consistency_issues:
            concerns.append("minor profile inconsistencies")

        if score.education_score < 0.40:
            concerns.append("limited educational background")

        if score.experience_alignment in ("significantly_over", "under"):
            concerns.append(f"experience {score.experience_alignment.replace('_', ' ')}")

        if score.recruiter_response_rate < 0.20 and score.recruiter_response_rate > 0:
            concerns.append("low recruiter response rate")

        if not concerns:
            return ""
        return "; ".join(concerns)

    def generate_batch(
        self,
        ranked_scores: List[HybridScore],
        candidates_by_id: Dict[str, Dict[str, Any]],
        jd_title: str = "AI Engineer",
        jd_required_skills: Optional[List[str]] = None,
    ) -> Dict[str, str]:
        """
        Generate explanations for a batch of ranked candidates.

        Args:
            ranked_scores: List of HybridScore objects (ranked order).
            candidates_by_id: Dict mapping candidate_id to candidate dict.
            jd_title: Job title from JD.
            jd_required_skills: Required skills from JD.

        Returns:
            Dict mapping candidate_id to explanation string.
        """
        explanations = {}
        for hs in ranked_scores:
            candidate = candidates_by_id.get(hs.candidate_id, {})
            explanations[hs.candidate_id] = self.generate(
                hs, candidate, jd_title, jd_required_skills
            )
        return explanations
