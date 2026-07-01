"""
TalentRank AI — Top-K Ranker
==============================
Heap-based Top-100 candidate selection using O(n log k) complexity.
Never sorts the entire candidate list — uses Python's heapq for efficiency.
Handles tie-breaking by ascending candidate_id per hackathon spec.
"""
import heapq
from typing import List, Tuple, Dict, Any

from utils.logger import get_logger
from ranking.hybrid_scorer import HybridScore

logger = get_logger(__name__)


class TopKRanker:
    """
    Maintains a min-heap of the Top-K candidates by final_score.

    Key properties:
        - O(n log k) time complexity where k=100
        - O(k) space complexity — stores only Top-K
        - Tie-breaking: lower candidate_id wins (ascending ASCII order)
        - Deterministic: same inputs always produce same ranking

    Usage:
        ranker = TopKRanker(top_k=100)
        for score in all_scores:
            ranker.push(score)
        top_100 = ranker.get_ranked()
    """

    def __init__(self, top_k: int = 100):
        """
        Initialize the ranker.

        Args:
            top_k: Number of top candidates to maintain (default 100).
        """
        self.top_k = top_k
        # Min-heap entries: (negative_score, candidate_id, HybridScore)
        # Negating score so that the min-heap acts as a max-heap by score.
        # candidate_id used for tie-breaking (ascending = lower id wins).
        self._heap: List[Tuple[float, str, HybridScore]] = []
        self._total_pushed = 0
        logger.info(f"TopKRanker initialized: top_k={top_k}")

    def push(self, hybrid_score: HybridScore) -> None:
        """
        Push a candidate score into the heap.

        Args:
            hybrid_score: HybridScore instance with final_score and candidate_id.
        """
        self._total_pushed += 1
        score = hybrid_score.final_score
        cid = hybrid_score.candidate_id

        # Entry: (-score, candidate_id, hybrid_score)
        # Python tuple comparison: first element, then second (alphabetical for tie)
        # Using -score: smaller (more negative) = higher score → min-heap gives us top
        # candidate_id: ascending alphabetical for tie-breaking (per spec)
        entry = (-score, cid, hybrid_score)

        if len(self._heap) < self.top_k:
            heapq.heappush(self._heap, entry)
        elif entry < self._heap[0]:
            # New entry is "better" (higher score or same score with lower id)
            heapq.heapreplace(self._heap, entry)

    def push_batch(self, scores: List[HybridScore]) -> None:
        """
        Push a batch of HybridScores efficiently.

        Args:
            scores: List of HybridScore instances.
        """
        for score in scores:
            self.push(score)

    def get_ranked(self) -> List[HybridScore]:
        """
        Return all Top-K candidates sorted by rank (descending score).

        Returns:
            List of HybridScore instances, rank 1 first (highest score).
        """
        # heapq.nsmallest gives us ascending (-score), which means descending score
        ranked = sorted(self._heap, key=lambda x: (x[0], x[1]))
        result = [entry[2] for entry in ranked]

        logger.info(
            f"TopKRanker: {self._total_pushed} candidates processed → "
            f"{len(result)} ranked. "
            f"Top score: {result[0].final_score:.4f}, "
            f"Last score: {result[-1].final_score:.4f}"
        )
        return result

    def get_top_n(self, n: int) -> List[HybridScore]:
        """
        Return top N candidates (n <= top_k).

        Args:
            n: Number of candidates to return.

        Returns:
            List of HybridScore instances, rank 1 first.
        """
        return self.get_ranked()[:n]

    def reset(self) -> None:
        """Reset the ranker for a fresh run."""
        self._heap = []
        self._total_pushed = 0

    @property
    def size(self) -> int:
        """Current number of candidates in the heap."""
        return len(self._heap)

    @property
    def total_processed(self) -> int:
        """Total candidates pushed to the ranker."""
        return self._total_pushed

    def get_score_stats(self) -> Dict[str, float]:
        """
        Get score distribution statistics for the current top-k.

        Returns:
            Dict with min, max, mean scores.
        """
        if not self._heap:
            return {"min": 0.0, "max": 0.0, "mean": 0.0}
        scores = [-entry[0] for entry in self._heap]
        return {
            "min": round(min(scores), 4),
            "max": round(max(scores), 4),
            "mean": round(sum(scores) / len(scores), 4),
        }
