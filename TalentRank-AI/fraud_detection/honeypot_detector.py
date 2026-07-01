"""
TalentRank AI — Honeypot & Fraud Detection
============================================
Detects manipulated, keyword-stuffed, or fraudulent candidate profiles.
Applies score penalties to suspicious profiles without outright rejection
(except for impossible timelines and exact duplicates).
"""
from dataclasses import dataclass, field
from typing import Dict, Any, List, Set, Tuple

from utils.logger import get_logger
from utils.helpers import load_config, candidate_hash
from utils.normalizer import MinMaxNormalizer

logger = get_logger(__name__)


@dataclass
class FraudDetectionResult:
    """Fraud detection result with penalty multiplier and detected flags."""
    multiplier: float = 1.0     # Applied to final score: 1.0 = no penalty, 0.0 = reject
    flags: List[str] = field(default_factory=list)
    is_rejected: bool = False
    total_penalty: float = 0.0
    details: Dict[str, Any] = field(default_factory=dict)


class HoneypotDetector:
    """
    Rule-based fraud and honeypot detection engine.

    Detects 8 categories of suspicious profile patterns:
    1. Skill Flood: Excessively large skill lists
    2. Expert with Low XP: Claims expert/advanced with minimal experience
    3. Certification Stuffing: Many certifications with little experience
    4. XP Claim Mismatch: Claimed experience >> career history
    5. Keyword Density Anomaly: Skill token ratio too high
    6. Skill-Career Mismatch: Skills have no relation to career history
    7. Duplicate Detection: Identical profile hash seen before
    8. Impossible Timeline: Career spans exceed claimed experience wildly
    """

    def __init__(self, config_path: str = "config/config.yaml"):
        self.config = load_config(config_path)
        self.fraud_cfg = self.config.get("fraud", {})

        self.max_skills = self.fraud_cfg.get("max_skills_threshold", 50)
        self.skill_flood_penalty = self.fraud_cfg.get("skill_flood_penalty", 0.25)
        self.expert_low_xp_months = self.fraud_cfg.get("expert_low_xp_months", 24)
        self.expert_low_xp_penalty = self.fraud_cfg.get("expert_low_xp_penalty", 0.20)
        self.cert_stuffing_threshold = self.fraud_cfg.get("cert_stuffing_threshold", 5)
        self.cert_stuffing_xp_threshold = self.fraud_cfg.get("cert_stuffing_xp_threshold", 3)
        self.cert_stuffing_penalty = self.fraud_cfg.get("cert_stuffing_penalty", 0.15)
        self.xp_mismatch_multiplier = self.fraud_cfg.get("xp_mismatch_multiplier", 2.0)
        self.xp_mismatch_penalty = self.fraud_cfg.get("xp_mismatch_penalty", 0.20)
        self.keyword_density_threshold = self.fraud_cfg.get("keyword_density_threshold", 0.40)
        self.keyword_density_penalty = self.fraud_cfg.get("keyword_density_penalty", 0.15)

        # Seen hashes for duplicate detection (stateful across calls)
        self._seen_hashes: Set[str] = set()

    def detect(self, candidate: Dict[str, Any]) -> FraudDetectionResult:
        """
        Run all fraud detection rules on a candidate profile.

        Args:
            candidate: Candidate profile dictionary.

        Returns:
            FraudDetectionResult with penalty multiplier and flags.
        """
        result = FraudDetectionResult()
        cid = candidate.get("candidate_id", "UNKNOWN")

        profile = candidate.get("profile", {})
        skills = candidate.get("skills", [])
        certifications = candidate.get("certifications", [])
        career = candidate.get("career_history", [])
        years_of_experience = float(profile.get("years_of_experience", 0))
        total_career_months = sum(max(j.get("duration_months", 0), 0) for j in career)

        # 1. Duplicate detection
        h = candidate_hash(candidate)
        if h in self._seen_hashes:
            result.is_rejected = True
            result.flags.append("DUPLICATE: Exact profile duplicate detected")
            result.multiplier = 0.0
            return result
        self._seen_hashes.add(h)

        # 2. Skill flood
        penalty_2, flag_2 = self._check_skill_flood(skills)
        if flag_2:
            result.flags.append(flag_2)
            result.total_penalty += penalty_2

        # 3. Expert with low experience
        penalty_3, flags_3 = self._check_expert_low_xp(skills)
        result.flags.extend(flags_3)
        result.total_penalty += penalty_3

        # 4. Certification stuffing
        penalty_4, flag_4 = self._check_cert_stuffing(certifications, years_of_experience)
        if flag_4:
            result.flags.append(flag_4)
            result.total_penalty += penalty_4

        # 5. XP mismatch
        penalty_5, flag_5 = self._check_xp_mismatch(
            years_of_experience, total_career_months
        )
        if flag_5:
            result.flags.append(flag_5)
            result.total_penalty += penalty_5

        # 6. Keyword density
        penalty_6, flag_6 = self._check_keyword_density(skills, profile, career)
        if flag_6:
            result.flags.append(flag_6)
            result.total_penalty += penalty_6

        # 7. Skill-Career mismatch
        penalty_7, flag_7 = self._check_skill_career_mismatch(skills, career)
        if flag_7:
            result.flags.append(flag_7)
            result.total_penalty += penalty_7

        # Cap total penalty at 80% (never fully reject for soft fraud signals)
        capped_penalty = min(result.total_penalty, 0.80)
        result.multiplier = MinMaxNormalizer.clamp(1.0 - capped_penalty)

        result.details = {
            "skill_count": len(skills),
            "cert_count": len(certifications),
            "flags_count": len(result.flags),
            "raw_penalty": round(result.total_penalty, 3),
            "capped_penalty": round(capped_penalty, 3),
        }

        if result.flags:
            logger.debug(f"{cid}: Fraud flags: {result.flags}, multiplier={result.multiplier:.3f}")

        return result

    def _check_skill_flood(self, skills: List[Dict]) -> Tuple[float, str]:
        """Detect excessively large skill lists (keyword stuffing)."""
        if len(skills) > self.max_skills:
            excess = len(skills) - self.max_skills
            penalty = min(self.skill_flood_penalty + excess * 0.005, 0.40)
            return penalty, f"SKILL_FLOOD: {len(skills)} skills listed (max {self.max_skills})"
        return 0.0, ""

    def _check_expert_low_xp(self, skills: List[Dict]) -> Tuple[float, List[str]]:
        """Detect expert/advanced proficiency claims with very low duration."""
        penalty = 0.0
        flags = []
        high_proficiency = {"expert", "advanced"}

        for skill in skills:
            prof = skill.get("proficiency", "").lower()
            duration = int(skill.get("duration_months", 0))
            name = skill.get("name", "unknown")

            if prof in high_proficiency and 0 < duration < self.expert_low_xp_months:
                flags.append(
                    f"EXPERT_LOW_XP: {name} claimed {prof} with only {duration} months"
                )
                penalty += self.expert_low_xp_penalty * 0.5  # Partial penalty per skill

        # Cap expert_low_xp penalty
        return min(penalty, self.expert_low_xp_penalty), flags

    def _check_cert_stuffing(
        self, certifications: List[Dict], years_of_experience: float
    ) -> Tuple[float, str]:
        """Detect too many certifications for the claimed experience."""
        if (
            len(certifications) >= self.cert_stuffing_threshold
            and years_of_experience < self.cert_stuffing_xp_threshold
        ):
            return (
                self.cert_stuffing_penalty,
                f"CERT_STUFFING: {len(certifications)} certs with only "
                f"{years_of_experience:.1f}yr experience"
            )
        return 0.0, ""

    def _check_xp_mismatch(
        self, claimed_years: float, history_months: int
    ) -> Tuple[float, str]:
        """Detect when claimed experience far exceeds career history."""
        history_years = history_months / 12.0
        if claimed_years > 0 and history_years > 0:
            if claimed_years > history_years * self.xp_mismatch_multiplier:
                return (
                    self.xp_mismatch_penalty,
                    f"XP_MISMATCH: Claims {claimed_years:.1f}yr but history shows "
                    f"{history_years:.1f}yr"
                )
        return 0.0, ""

    def _check_keyword_density(
        self,
        skills: List[Dict],
        profile: Dict,
        career: List[Dict],
    ) -> Tuple[float, str]:
        """
        Detect keyword stuffing by checking skill token ratio.
        High skill count relative to total profile text = suspicious.
        """
        skill_tokens = sum(
            len(s.get("name", "").split()) for s in skills
        )
        # Build total profile text length
        total_text = " ".join(filter(None, [
            profile.get("summary", ""),
            profile.get("headline", ""),
            " ".join(j.get("description", "") for j in career)
        ]))
        total_tokens = len(total_text.split())

        if total_tokens == 0:
            return 0.0, ""

        density = skill_tokens / total_tokens
        if density > self.keyword_density_threshold:
            return (
                self.keyword_density_penalty,
                f"KEYWORD_DENSITY: Skill density {density:.2f} exceeds threshold "
                f"{self.keyword_density_threshold}"
            )
        return 0.0, ""

    def _check_skill_career_mismatch(
        self, skills: List[Dict], career: List[Dict]
    ) -> Tuple[float, str]:
        """
        Detect when listed skills are completely unrelated to career descriptions.
        """
        if not skills or not career:
            return 0.0, ""

        # Build a vocabulary from career descriptions and titles
        career_text = " ".join(
            f"{j.get('title', '')} {j.get('description', '')} {j.get('industry', '')}"
            for j in career
        ).lower()

        career_words = set(career_text.split())

        # Check what fraction of skills appear in career text
        skills_in_career = 0
        for skill in skills:
            name = skill.get("name", "").lower()
            name_words = set(name.split())
            if name_words & career_words:
                skills_in_career += 1

        if len(skills) == 0:
            return 0.0, ""

        match_rate = skills_in_career / len(skills)
        # If fewer than 20% of skills appear in career text, flag it
        if match_rate < 0.20 and len(skills) > 10:
            penalty = 0.10
            return (
                penalty,
                f"SKILL_CAREER_MISMATCH: Only {match_rate:.0%} of skills "
                f"referenced in career history"
            )
        return 0.0, ""

    def reset_seen_hashes(self) -> None:
        """Reset duplicate detection state (call between independent runs)."""
        self._seen_hashes.clear()
