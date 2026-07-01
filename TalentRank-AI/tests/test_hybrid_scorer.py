"""
TalentRank AI — Unit Tests: Hybrid Scorer (standalone)
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
from ranking.hybrid_scorer import HybridScorer
from ranking.top_k_ranker import TopKRanker


class TestTopKRanker:
    def test_maintains_top_k(self):
        ranker = TopKRanker(top_k=5)
        from ranking.hybrid_scorer import HybridScore
        for i in range(20):
            hs = HybridScore(candidate_id=f"CAND_{i:07d}", final_score=i / 20.0)
            ranker.push(hs)
        ranked = ranker.get_ranked()
        assert len(ranked) == 5
        assert ranked[0].final_score == pytest.approx(19 / 20.0)

    def test_tie_breaking_by_candidate_id(self):
        ranker = TopKRanker(top_k=2)
        from ranking.hybrid_scorer import HybridScore
        hs_b = HybridScore(candidate_id="CAND_0000002", final_score=0.5)
        hs_a = HybridScore(candidate_id="CAND_0000001", final_score=0.5)
        ranker.push(hs_b)
        ranker.push(hs_a)
        ranked = ranker.get_ranked()
        # Both have same score; CAND_0000001 should come first (ascending)
        assert ranked[0].candidate_id == "CAND_0000001"

    def test_push_batch(self):
        ranker = TopKRanker(top_k=3)
        from ranking.hybrid_scorer import HybridScore
        batch = [HybridScore(candidate_id=f"CAND_{i:07d}", final_score=i*0.1) for i in range(10)]
        ranker.push_batch(batch)
        assert ranker.size == 3

    def test_reset(self):
        ranker = TopKRanker(top_k=10)
        from ranking.hybrid_scorer import HybridScore
        ranker.push(HybridScore(candidate_id="CAND_0000001", final_score=0.5))
        ranker.reset()
        assert ranker.size == 0
        assert ranker.total_processed == 0
