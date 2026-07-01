"""
TalentRank AI — Unit Tests: Job Parser
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
from parser.job_parser import JobParser, JobRequirements
from utils.helpers import extract_years_from_text


class TestYearsExtraction:
    def test_range_pattern(self):
        text = "We need someone with 5-8 years of experience."
        min_exp, max_exp = extract_years_from_text(text)
        assert min_exp == 5.0
        assert max_exp == 8.0

    def test_to_pattern(self):
        text = "Requires 3 to 6 years experience in ML."
        min_exp, max_exp = extract_years_from_text(text)
        assert min_exp == 3.0
        assert max_exp == 6.0

    def test_plus_pattern(self):
        text = "Minimum 5+ years of experience required."
        min_exp, max_exp = extract_years_from_text(text)
        assert min_exp == 5.0

    def test_no_experience(self):
        text = "Looking for a talented engineer."
        min_exp, max_exp = extract_years_from_text(text)
        assert min_exp is None
        assert max_exp is None


class TestJobParser:
    def setup_method(self):
        self.parser = JobParser()

    def test_parse_text_basic(self):
        jd = """
        AI Engineer
        We are looking for an AI Engineer with 5-8 years of experience.
        Required skills: Python, TensorFlow, Docker, AWS
        Work mode: Hybrid
        Location: Bangalore
        Education: B.Tech in Computer Science
        """
        req = self.parser.parse_text(jd)
        assert isinstance(req, JobRequirements)
        assert req.min_experience <= 5.0
        assert req.max_experience >= 8.0

    def test_required_skills_extracted(self):
        jd = "AI Engineer role requiring Python, TensorFlow, and Docker expertise."
        req = self.parser.parse_text(jd)
        # Skills should be present
        all_skills = req.required_skills + req.preferred_skills
        all_skills_lower = [s.lower() for s in all_skills]
        assert any("python" in s or "deep learning" in s for s in all_skills_lower)

    def test_embedding_text_generated(self):
        jd = "Machine learning engineer with Python and TensorFlow skills."
        req = self.parser.parse_text(jd)
        assert req.jd_embedding_text != ""
        assert len(req.jd_embedding_text) > 10

    def test_work_mode_extraction(self):
        assert self.parser._extract_work_mode("remote work available") == "remote"
        assert self.parser._extract_work_mode("hybrid position") == "hybrid"
        assert self.parser._extract_work_mode("onsite required") == "onsite"

    def test_defaults_on_empty_jd(self):
        req = self.parser.parse_text("")
        assert req.min_experience >= 0
        assert req.max_experience >= req.min_experience
