"""
TalentRank AI — Unit Tests: Semantic Matcher (lightweight, no model download)
Tests the text building and score range logic without loading the full model.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
import numpy as np
from unittest.mock import MagicMock, patch
from semantic.semantic_matcher import SemanticMatcher


SAMPLE_CANDIDATE = {
    "candidate_id": "CAND_0000001",
    "profile": {
        "headline": "AI Engineer with Python and TensorFlow",
        "current_title": "Senior AI Engineer",
        "summary": "Expert in machine learning and deep learning.",
    },
    "career_history": [
        {"title": "ML Engineer", "description": "Built models with PyTorch and scikit-learn."}
    ],
    "skills": [
        {"name": "Python"}, {"name": "TensorFlow"}, {"name": "PyTorch"}
    ],
    "certifications": [{"name": "AWS Machine Learning Specialty"}],
}


class TestSemanticMatcher:
    def setup_method(self):
        self.matcher = SemanticMatcher()

    def test_build_candidate_text_not_empty(self):
        text = self.matcher._build_candidate_embedding_text(SAMPLE_CANDIDATE)
        assert len(text) > 0
        assert "python" in text.lower() or "ai" in text.lower()

    def test_build_candidate_text_truncated(self):
        # Create a very long summary
        big_candidate = dict(SAMPLE_CANDIDATE)
        big_candidate["profile"] = dict(SAMPLE_CANDIDATE["profile"])
        big_candidate["profile"]["summary"] = "A" * 5000
        text = self.matcher._build_candidate_embedding_text(big_candidate)
        # Should be truncated
        assert len(text) <= self.matcher.max_tokens * 4 + 500

    def test_skill_expansion(self):
        text = "tensorflow pytorch deep learning"
        expanded = self.matcher._expand_text_skills(text)
        # Should have added related terms
        assert len(expanded) >= len(text)

    @patch.object(SemanticMatcher, '_load_model')
    def test_score_candidates_uses_batches(self, mock_load):
        """Test that batch scoring works correctly with a mocked model."""
        mock_model = MagicMock()
        # Return normalized random embeddings
        def mock_encode(texts, **kwargs):
            n = len(texts) if isinstance(texts, list) else 1
            embs = np.random.randn(n, 384).astype(np.float32)
            # Normalize
            norms = np.linalg.norm(embs, axis=1, keepdims=True)
            return embs / norms
        mock_model.encode = mock_encode
        mock_load.return_value = mock_model

        self.matcher._model = mock_model
        self.matcher._jd_embedding = np.random.randn(384).astype(np.float32)
        self.matcher._jd_embedding /= np.linalg.norm(self.matcher._jd_embedding)

        candidates = [SAMPLE_CANDIDATE] * 10
        scores = self.matcher.score_candidates(candidates, self.matcher._jd_embedding)

        assert len(scores) == 10
        assert all(0.0 <= s <= 1.0 for s in scores)
