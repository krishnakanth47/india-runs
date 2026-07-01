"""
TalentRank AI — Unit Tests: Submission Format
Tests that submission output matches hackathon validation requirements.
"""
import csv
import re
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
from ranking.hybrid_scorer import HybridScore
from output.submission_writer import SubmissionWriter


CANDIDATE_ID_PATTERN = re.compile(r"^CAND_[0-9]{7}$")


def make_hybrid_score(cid: str, score: float) -> HybridScore:
    """Helper to create a HybridScore for testing."""
    return HybridScore(
        candidate_id=cid,
        final_score=score,
        semantic_score=score,
        career_score=score,
        experience_score=score,
        behavior_score=score,
        education_score=score,
        certification_score=score,
        consistency_score=score,
        fraud_multiplier=1.0,
        experience_years=5.0,
        experience_alignment="perfect",
    )


class TestSubmissionFormat:
    def setup_method(self):
        self.output_dir = Path("output/test_submissions")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.writer = SubmissionWriter(
            output_path=str(self.output_dir / "test_submission.csv")
        )

    def _make_100_candidates(self) -> tuple:
        """Create exactly 100 HybridScores and explanations."""
        scores = []
        explanations = {}
        for i in range(100):
            cid = f"CAND_{i:07d}"
            score = max(0.001, 1.0 - i * 0.009)
            hs = make_hybrid_score(cid, score)
            scores.append(hs)
            explanations[cid] = f"Test candidate {i+1} with score {score:.4f}."
        return scores, explanations

    def test_writes_exactly_100_rows(self):
        scores, explanations = self._make_100_candidates()
        out_path = self.writer.write(scores, explanations)
        with open(out_path, "r", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        assert len(rows) == 100

    def test_correct_header(self):
        scores, explanations = self._make_100_candidates()
        out_path = self.writer.write(scores, explanations)
        with open(out_path, "r", encoding="utf-8") as f:
            reader = csv.reader(f)
            header = next(reader)
        assert header == ["candidate_id", "rank", "score", "reasoning"]

    def test_ranks_are_1_to_100(self):
        scores, explanations = self._make_100_candidates()
        out_path = self.writer.write(scores, explanations)
        with open(out_path, "r", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        ranks = {int(r["rank"]) for r in rows}
        assert ranks == set(range(1, 101))

    def test_scores_non_increasing(self):
        scores, explanations = self._make_100_candidates()
        out_path = self.writer.write(scores, explanations)
        with open(out_path, "r", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        score_values = [float(r["score"]) for r in rows]
        for i in range(len(score_values) - 1):
            assert score_values[i] >= score_values[i + 1] - 0.0001

    def test_unique_candidate_ids(self):
        scores, explanations = self._make_100_candidates()
        out_path = self.writer.write(scores, explanations)
        with open(out_path, "r", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        ids = [r["candidate_id"] for r in rows]
        assert len(ids) == len(set(ids))

    def test_candidate_id_format(self):
        scores, explanations = self._make_100_candidates()
        out_path = self.writer.write(scores, explanations)
        with open(out_path, "r", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        for row in rows:
            assert CANDIDATE_ID_PATTERN.match(row["candidate_id"]), \
                f"Invalid candidate_id: {row['candidate_id']}"

    def test_reasoning_not_empty(self):
        scores, explanations = self._make_100_candidates()
        out_path = self.writer.write(scores, explanations)
        with open(out_path, "r", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        for row in rows:
            assert row["reasoning"].strip() != ""
