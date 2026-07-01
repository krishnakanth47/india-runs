"""
TalentRank AI — Unit Tests: Career Analyzer
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
from career.career_analyzer import CareerAnalyzer


SAMPLE_CANDIDATE = {
    "candidate_id": "CAND_0000001",
    "profile": {"years_of_experience": 6.0},
    "career_history": [
        {
            "company": "TCS",
            "title": "Junior Engineer",
            "start_date": "2018-01-01",
            "end_date": "2020-01-01",
            "duration_months": 24,
            "is_current": False,
            "industry": "IT Services",
            "company_size": "10001+",
            "description": "Built ML pipelines using Python and TensorFlow.",
        },
        {
            "company": "Infosys",
            "title": "Senior AI Engineer",
            "start_date": "2020-02-01",
            "end_date": None,
            "duration_months": 52,
            "is_current": True,
            "industry": "IT Services",
            "company_size": "10001+",
            "description": "Led AI development team for enterprise applications.",
        },
    ],
}

MINIMAL_CANDIDATE = {
    "candidate_id": "CAND_0000002",
    "profile": {"years_of_experience": 0},
    "career_history": [],
}


class TestCareerAnalyzer:
    def setup_method(self):
        self.analyzer = CareerAnalyzer()

    def test_score_is_in_range(self):
        breakdown = self.analyzer.analyze(SAMPLE_CANDIDATE, "AI Engineer")
        assert 0.0 <= breakdown.total <= 1.0

    def test_progression_detected(self):
        breakdown = self.analyzer.analyze(SAMPLE_CANDIDATE, "AI Engineer")
        # Junior -> Senior progression should score well
        assert breakdown.progression > 0.3

    def test_stability_with_decent_tenure(self):
        breakdown = self.analyzer.analyze(SAMPLE_CANDIDATE, "AI Engineer")
        # Both jobs are 24+ months, should have good stability
        assert breakdown.stability > 0.4

    def test_empty_career_history(self):
        breakdown = self.analyzer.analyze(MINIMAL_CANDIDATE, "AI Engineer")
        assert breakdown.total == 0.0
        assert breakdown.job_count == 0

    def test_leadership_detection(self):
        candidate_with_leadership = {
            "candidate_id": "CAND_LEAD",
            "profile": {"years_of_experience": 10},
            "career_history": [{
                "company": "Company",
                "title": "Engineering Manager",
                "start_date": "2018-01-01",
                "end_date": None,
                "duration_months": 72,
                "is_current": True,
                "industry": "Technology",
                "company_size": "1001-5000",
                "description": "Led a team of 15 engineers.",
            }],
        }
        breakdown = self.analyzer.analyze(candidate_with_leadership, "AI Engineer")
        assert breakdown.has_leadership is True
        assert breakdown.leadership > 0.3

    def test_industry_relevance(self):
        breakdown = self.analyzer.analyze(
            SAMPLE_CANDIDATE, "AI Engineer",
            jd_industries=["IT Services", "Technology"]
        )
        # Both jobs are in IT Services → high relevance
        assert breakdown.industry_relevance > 0.7

    def test_details_populated(self):
        breakdown = self.analyzer.analyze(SAMPLE_CANDIDATE, "AI Engineer")
        assert "progression" in breakdown.details
        assert "stability" in breakdown.details
        assert "gap_months" in breakdown.details
