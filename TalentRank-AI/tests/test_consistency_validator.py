"""
TalentRank AI — Unit Tests: Consistency Validator & Hybrid Scorer
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
from validator.consistency_validator import ConsistencyValidator
from ranking.hybrid_scorer import HybridScorer


# ── Consistency Tests ─────────────────────────────────────────────────────────

class TestConsistencyValidator:
    def setup_method(self):
        self.validator = ConsistencyValidator()

    def test_clean_profile_high_score(self):
        candidate = {
            "candidate_id": "CAND_CLEAN",
            "profile": {"years_of_experience": 5.0},
            "career_history": [
                {
                    "company": "A",
                    "title": "Engineer",
                    "start_date": "2019-01-01",
                    "end_date": "2021-12-31",
                    "duration_months": 36,
                    "is_current": False,
                    "industry": "Tech",
                    "company_size": "201-500",
                    "description": "Python ML development."
                },
                {
                    "company": "B",
                    "title": "Senior Engineer",
                    "start_date": "2022-01-01",
                    "end_date": None,
                    "duration_months": 30,
                    "is_current": True,
                    "industry": "Tech",
                    "company_size": "1001-5000",
                    "description": "Leading AI projects."
                },
            ],
            "education": [{"institution": "IIT", "degree": "B.Tech", "field_of_study": "CS",
                           "start_year": 2015, "end_year": 2019, "grade": "8.5", "tier": "tier_1"}],
            "skills": [{"name": "Python", "proficiency": "expert", "endorsements": 50, "duration_months": 60}],
        }
        breakdown = self.validator.validate(candidate)
        assert breakdown.total >= 0.7
        assert len(breakdown.issues) == 0

    def test_overlapping_jobs_detected(self):
        candidate = {
            "candidate_id": "CAND_OVERLAP",
            "profile": {"years_of_experience": 5.0},
            "career_history": [
                {"company": "A", "title": "Engineer", "start_date": "2019-01-01",
                 "end_date": "2021-12-31", "duration_months": 36, "is_current": False,
                 "industry": "Tech", "company_size": "201-500", "description": "Work"},
                {"company": "B", "title": "Engineer", "start_date": "2020-06-01",
                 "end_date": "2022-12-31", "duration_months": 30, "is_current": False,
                 "industry": "Tech", "company_size": "201-500", "description": "Work"},
            ],
            "education": [],
            "skills": [],
        }
        breakdown = self.validator.validate(candidate)
        assert breakdown.overlap_penalty > 0.0

    def test_score_bounded(self):
        candidate = {"candidate_id": "CAND_X", "profile": {}, "career_history": [], "education": [], "skills": []}
        breakdown = self.validator.validate(candidate)
        assert 0.0 <= breakdown.total <= 1.0


# ── Hybrid Scorer Tests ───────────────────────────────────────────────────────

class TestHybridScorer:
    def setup_method(self):
        self.scorer = HybridScorer()

    def test_weights_sum_to_one(self):
        total = sum(self.scorer.weights.values())
        assert abs(total - 1.0) < 0.001

    def test_perfect_candidate_score(self):
        hs = self.scorer.score(
            candidate_id="CAND_PERFECT",
            semantic_score=1.0,
            career_score=1.0,
            experience_score=1.0,
            behavior_score=1.0,
            education_score=1.0,
            certification_score=1.0,
            consistency_score=1.0,
            fraud_multiplier=1.0,
        )
        assert abs(hs.final_score - 1.0) < 0.001

    def test_fraud_rejected_candidate(self):
        hs = self.scorer.score(
            candidate_id="CAND_FRAUD",
            semantic_score=0.9,
            career_score=0.8,
            experience_score=0.7,
            behavior_score=0.9,
            education_score=0.8,
            certification_score=0.7,
            consistency_score=0.9,
            fraud_multiplier=0.0,  # Fully rejected
        )
        assert hs.final_score == 0.0

    def test_score_bounded_0_1(self):
        hs = self.scorer.score(
            candidate_id="CAND_TEST",
            semantic_score=0.5,
            career_score=0.5,
            experience_score=0.5,
            behavior_score=0.5,
            education_score=0.5,
            certification_score=0.5,
            consistency_score=0.5,
        )
        assert 0.0 <= hs.final_score <= 1.0

    def test_weights_used_in_score(self):
        # Higher semantic score should give higher final score
        hs_high = self.scorer.score("A", 0.9, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5)
        hs_low = self.scorer.score("B", 0.1, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5)
        assert hs_high.final_score > hs_low.final_score
