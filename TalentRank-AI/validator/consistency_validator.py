"""
TalentRank AI — Profile Consistency Validator
===============================================
Validates candidate profiles for internal consistency and data integrity.
Detects impossible timelines, experience mismatches, and inflation.
"""
from dataclasses import dataclass, field
from datetime import date
from typing import Dict, Any, List, Tuple

from utils.logger import get_logger
from utils.helpers import load_config, parse_date, months_between, today
from utils.normalizer import MinMaxNormalizer

logger = get_logger(__name__)


@dataclass
class ConsistencyScoreBreakdown:
    """Detailed consistency validation breakdown."""
    total: float = 1.0          # Starts at 1.0, deductions applied
    overlap_penalty: float = 0.0
    xp_mismatch_penalty: float = 0.0
    edu_timeline_penalty: float = 0.0
    skill_inflation_penalty: float = 0.0
    future_date_penalty: float = 0.0
    issues: List[str] = field(default_factory=list)
    details: Dict[str, Any] = field(default_factory=dict)


class ConsistencyValidator:
    """
    Validates profile data integrity across 5 dimensions:

    1. Employment Overlap: Jobs with overlapping date ranges
    2. Experience Mismatch: Claimed XP vs. sum of career history
    3. Education Timeline: Graduation must precede first employment
    4. Skill Duration Inflation: Skill months >> total career months
    5. Future Dates: End dates that are in the future
    """

    def __init__(self, config_path: str = "config/config.yaml"):
        self.config = load_config(config_path)
        consistency_cfg = self.config.get("consistency", {})
        self.overlap_penalty_per_month = consistency_cfg.get("overlap_penalty_per_month", 0.02)
        self.max_overlap_penalty = consistency_cfg.get("max_overlap_penalty", 0.20)
        self.xp_mismatch_tolerance = consistency_cfg.get("xp_mismatch_tolerance", 0.30)
        self.xp_mismatch_penalty = consistency_cfg.get("xp_mismatch_penalty", 0.15)
        self.skill_inflation_ratio = consistency_cfg.get("skill_duration_inflation_ratio", 1.5)
        self.skill_inflation_penalty = consistency_cfg.get("skill_inflation_penalty", 0.10)

    def validate(self, candidate: Dict[str, Any]) -> ConsistencyScoreBreakdown:
        """
        Run all consistency checks on a candidate profile.

        Args:
            candidate: Candidate profile dictionary.

        Returns:
            ConsistencyScoreBreakdown starting at 1.0 with penalties applied.
        """
        breakdown = ConsistencyScoreBreakdown()
        cid = candidate.get("candidate_id", "UNKNOWN")

        career = candidate.get("career_history", [])
        education = candidate.get("education", [])
        skills = candidate.get("skills", [])
        profile = candidate.get("profile", {})

        # 1. Check employment overlaps
        overlap_p, overlap_months = self._check_employment_overlap(career)
        breakdown.overlap_penalty = overlap_p
        if overlap_p > 0:
            breakdown.issues.append(
                f"Employment overlap detected ({overlap_months} months)"
            )

        # 2. Check experience claim mismatch
        xp_p, claimed, history = self._check_experience_mismatch(profile, career)
        breakdown.xp_mismatch_penalty = xp_p
        if xp_p > 0:
            breakdown.issues.append(
                f"Experience claim mismatch: claims {claimed:.1f}yr vs "
                f"{history:.1f}yr in history"
            )

        # 3. Check education timeline
        edu_p, edu_issue = self._check_education_timeline(education, career)
        breakdown.edu_timeline_penalty = edu_p
        if edu_issue:
            breakdown.issues.append(edu_issue)

        # 4. Check skill duration inflation
        skill_p, skill_issue = self._check_skill_duration_inflation(
            skills, profile.get("years_of_experience", 0)
        )
        breakdown.skill_inflation_penalty = skill_p
        if skill_issue:
            breakdown.issues.append(skill_issue)

        # 5. Check future dates
        future_p = self._check_future_dates(career)
        breakdown.future_date_penalty = future_p
        if future_p > 0:
            breakdown.issues.append("Future end_date detected in career history")

        # Final score = 1.0 - all penalties (floored at 0.0)
        total_penalty = (
            breakdown.overlap_penalty
            + breakdown.xp_mismatch_penalty
            + breakdown.edu_timeline_penalty
            + breakdown.skill_inflation_penalty
            + breakdown.future_date_penalty
        )
        breakdown.total = MinMaxNormalizer.clamp(1.0 - total_penalty)

        breakdown.details = {
            "overlap_penalty": round(breakdown.overlap_penalty, 3),
            "xp_mismatch_penalty": round(breakdown.xp_mismatch_penalty, 3),
            "edu_timeline_penalty": round(breakdown.edu_timeline_penalty, 3),
            "skill_inflation_penalty": round(breakdown.skill_inflation_penalty, 3),
            "future_date_penalty": round(breakdown.future_date_penalty, 3),
            "issues_count": len(breakdown.issues),
        }

        if breakdown.issues:
            logger.debug(f"{cid}: consistency issues: {breakdown.issues}")

        return breakdown

    def _check_employment_overlap(
        self, career: List[Dict]
    ) -> Tuple[float, int]:
        """
        Detect overlapping employment periods.
        Two jobs overlap if one starts before another ends.
        """
        total_overlap_months = 0
        current_date = today()

        # Build date intervals
        intervals = []
        for job in career:
            start = parse_date(job.get("start_date"))
            end = parse_date(job.get("end_date")) if not job.get("is_current") else current_date
            if start and end and end > start:
                intervals.append((start, end))

        # Check all pairs for overlap
        for i in range(len(intervals)):
            for j in range(i + 1, len(intervals)):
                s1, e1 = intervals[i]
                s2, e2 = intervals[j]
                # Overlap exists if max(s1,s2) < min(e1,e2)
                overlap_start = max(s1, s2)
                overlap_end = min(e1, e2)
                if overlap_start < overlap_end:
                    overlap_months = months_between(overlap_start, overlap_end)
                    if overlap_months > 1:  # Allow 1-month grace
                        total_overlap_months += overlap_months - 1

        penalty = min(
            total_overlap_months * self.overlap_penalty_per_month,
            self.max_overlap_penalty
        )
        return penalty, total_overlap_months

    def _check_experience_mismatch(
        self, profile: Dict, career: List[Dict]
    ) -> Tuple[float, float, float]:
        """
        Compare claimed years_of_experience with sum of career history.
        """
        claimed_years = float(profile.get("years_of_experience", 0))
        history_months = sum(max(j.get("duration_months", 0), 0) for j in career)
        history_years = history_months / 12.0

        if claimed_years == 0:
            return 0.0, 0.0, history_years

        # Allow tolerance (career overlaps, volunteering, freelancing, etc.)
        ratio = abs(claimed_years - history_years) / max(claimed_years, 1.0)

        if ratio > self.xp_mismatch_tolerance:
            # Severe mismatch
            penalty = min(self.xp_mismatch_penalty, ratio * 0.15)
            return penalty, claimed_years, history_years

        return 0.0, claimed_years, history_years

    def _check_education_timeline(
        self, education: List[Dict], career: List[Dict]
    ) -> Tuple[float, str]:
        """
        Verify graduation year precedes first employment.
        """
        if not education or not career:
            return 0.0, ""

        # Find first job start date
        start_dates = [
            parse_date(j.get("start_date")) for j in career if j.get("start_date")
        ]
        start_dates = [d for d in start_dates if d is not None]
        if not start_dates:
            return 0.0, ""

        first_job_year = min(start_dates).year

        # Find latest graduation year
        grad_years = []
        for edu in education:
            end_year = edu.get("end_year")
            if end_year and isinstance(end_year, int):
                grad_years.append(end_year)

        if not grad_years:
            return 0.0, ""

        latest_grad = max(grad_years)

        # Graduation more than 2 years after first job is suspicious
        if latest_grad > first_job_year + 2:
            return 0.10, f"Education end_year {latest_grad} is after first job {first_job_year}"

        return 0.0, ""

    def _check_skill_duration_inflation(
        self, skills: List[Dict], years_of_experience: float
    ) -> Tuple[float, str]:
        """
        Detect skill duration inflation: total skill months >> career months.
        A candidate can't have 10 years of 20 different skills with 5 years career.
        """
        total_career_months = max(years_of_experience * 12, 1)
        total_skill_months = sum(
            max(s.get("duration_months", 0), 0) for s in skills
        )

        # Skills can run in parallel, so some inflation is expected.
        # Flag if average skill duration per skill * skill_count >> career
        if len(skills) == 0:
            return 0.0, ""

        avg_skill_months = total_skill_months / len(skills)
        # The maximum reasonable: each skill used for full career duration
        if avg_skill_months > total_career_months * self.skill_inflation_ratio:
            return (
                self.skill_inflation_penalty,
                f"Skill duration inflation: avg skill {avg_skill_months:.0f}mo "
                f"vs career {total_career_months:.0f}mo"
            )

        return 0.0, ""

    def _check_future_dates(self, career: List[Dict]) -> float:
        """
        Penalize non-current jobs with future end_dates.
        """
        current = today()
        future_count = 0

        for job in career:
            if job.get("is_current", False):
                continue  # Current jobs with null end_date are valid
            end_date = parse_date(job.get("end_date"))
            if end_date and end_date > current:
                future_count += 1

        # Small penalty per future date (data quality issue)
        return min(future_count * 0.05, 0.15)
