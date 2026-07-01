"""
TalentRank AI — Stage 1: Sparse Retriever
==========================================
TF-IDF based fast retrieval to filter ~100K candidates to Top-5000.
This stage removes ~95% of candidates before expensive semantic analysis.
Uses batch processing and a min-heap to maintain Top-K without storing all scores.
"""
import heapq
import gc
from typing import Dict, Any, List, Tuple, Optional

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from utils.logger import get_logger
from utils.helpers import load_config, build_candidate_text
from retrieval.candidate_streamer import CandidateStreamer

logger = get_logger(__name__)


class SparseRetriever:
    """
    Stage 1 retrieval using TF-IDF similarity.

    Strategy:
        - Stream all candidates from disk
        - Build text representations on the fly
        - Vectorize in batches using a pre-fitted TF-IDF on JD + batch texts
        - Maintain a min-heap of Top-K (default 5000) candidates
        - Return sorted Top-K list for Stage 2

    Memory complexity: O(batch_size * vocab_size) — does NOT store all candidates.
    Time complexity: O(n * vocab_size / batch_size) — linear in candidates.
    """

    def __init__(self, config_path: str = "config/config.yaml"):
        """
        Initialize the sparse retriever with config settings.

        Args:
            config_path: Path to config.yaml.
        """
        self.config = load_config(config_path)
        retrieval_cfg = self.config.get("retrieval", {})
        self.top_k = retrieval_cfg.get("stage1_top_k", 5000)
        self.batch_size = retrieval_cfg.get("tfidf_batch_size", 1000)
        self.max_features = retrieval_cfg.get("tfidf_max_features", 10000)
        self.ngram_range = tuple(retrieval_cfg.get("tfidf_ngram_range", [1, 2]))

        self._vectorizer: Optional[TfidfVectorizer] = None
        self._jd_vector: Optional[np.ndarray] = None
        logger.info(
            f"SparseRetriever initialized: top_k={self.top_k}, "
            f"batch_size={self.batch_size}, max_features={self.max_features}"
        )

    def _build_vectorizer(self, jd_text: str) -> None:
        """
        Initialize and pre-fit TF-IDF vectorizer on JD text.
        The vectorizer will be updated incrementally with each batch.

        Args:
            jd_text: Job Description text blob.
        """
        self._vectorizer = TfidfVectorizer(
            max_features=self.max_features,
            ngram_range=self.ngram_range,
            sublinear_tf=True,       # Apply log normalization to TF
            min_df=1,
            strip_accents="unicode",
            analyzer="word",
            stop_words="english",
        )
        # Fit on JD text first as seed vocabulary
        self._vectorizer.fit([jd_text])
        logger.debug("TF-IDF vectorizer pre-seeded on JD text.")

    def retrieve(
        self,
        jd_text: str,
        candidates_file: str,
    ) -> List[Tuple[float, str, Dict[str, Any]]]:
        """
        Run Stage 1 retrieval: stream all candidates and return Top-K by TF-IDF score.

        Args:
            jd_text: Concatenated Job Description text for TF-IDF comparison.
            candidates_file: Path to candidates.jsonl or .json file.

        Returns:
            List of (score, candidate_id, candidate_dict) sorted descending by score.
            Maximum length = self.top_k.
        """
        logger.info(f"Stage 1 TF-IDF retrieval starting — file: {candidates_file}")

        streamer = CandidateStreamer(candidates_file)

        # Min-heap: (score, candidate_id, candidate_dict)
        # Using negative score because heapq is a min-heap
        heap: List[Tuple[float, str, Dict[str, Any]]] = []

        # Batch accumulators
        batch_candidates: List[Dict[str, Any]] = []
        batch_texts: List[str] = []
        total_processed = 0
        batch_num = 0

        # Collect all texts first for a proper fit (two-pass for small datasets)
        # For large datasets, use incremental approach
        all_texts_for_fit: List[str] = [jd_text]

        # Pass 1: collect sample for fitting (first 10K candidates)
        logger.info("Collecting vocabulary sample for TF-IDF fitting...")
        sample_count = 0
        for _, text in streamer.stream_with_text():
            all_texts_for_fit.append(text)
            sample_count += 1
            if sample_count >= 10000:
                break

        # Fit vectorizer on JD + sample
        self._vectorizer = TfidfVectorizer(
            max_features=self.max_features,
            ngram_range=self.ngram_range,
            sublinear_tf=True,
            min_df=1,
            strip_accents="unicode",
            analyzer="word",
            stop_words="english",
        )
        self._vectorizer.fit(all_texts_for_fit)
        del all_texts_for_fit
        gc.collect()
        logger.info("TF-IDF vectorizer fitted.")

        # Pre-compute JD vector
        jd_vector = self._vectorizer.transform([jd_text])

        # Pass 2: stream all candidates and score in batches
        logger.info("Pass 2: Scoring all candidates...")
        for candidate, text in streamer.stream_with_text():
            batch_candidates.append(candidate)
            batch_texts.append(text)

            if len(batch_candidates) >= self.batch_size:
                batch_num += 1
                scores = self._score_batch(jd_vector, batch_texts)
                self._update_heap(heap, scores, batch_candidates)
                total_processed += len(batch_candidates)

                if total_processed % 10000 == 0:
                    logger.info(f"  Processed {total_processed:,} candidates...")

                batch_candidates = []
                batch_texts = []
                gc.collect()

        # Process remaining batch
        if batch_candidates:
            scores = self._score_batch(jd_vector, batch_texts)
            self._update_heap(heap, scores, batch_candidates)
            total_processed += len(batch_candidates)

        logger.info(
            f"Stage 1 complete: {total_processed:,} candidates scanned → "
            f"{len(heap)} kept in Top-{self.top_k}"
        )

        # Return sorted descending by score
        results = sorted(heap, key=lambda x: x[0], reverse=True)
        return results

    def _score_batch(
        self,
        jd_vector: np.ndarray,
        batch_texts: List[str],
    ) -> np.ndarray:
        """
        Compute TF-IDF cosine similarity for a batch of candidate texts.

        Args:
            jd_vector: Pre-computed JD TF-IDF vector.
            batch_texts: List of candidate text blobs.

        Returns:
            1D numpy array of similarity scores.
        """
        batch_matrix = self._vectorizer.transform(batch_texts)
        similarities = cosine_similarity(jd_vector, batch_matrix).flatten()
        return similarities

    def _update_heap(
        self,
        heap: list,
        scores: np.ndarray,
        candidates: List[Dict[str, Any]],
    ) -> None:
        """
        Update the min-heap with batch results, keeping only Top-K.

        Args:
            heap: Current min-heap list (mutated in-place).
            scores: Array of similarity scores for this batch.
            candidates: Corresponding candidate dictionaries.
        """
        for score, candidate in zip(scores, candidates):
            cid = candidate.get("candidate_id", "UNKNOWN")
            entry = (float(score), cid, candidate)

            if len(heap) < self.top_k:
                heapq.heappush(heap, entry)
            elif score > heap[0][0]:
                heapq.heapreplace(heap, entry)
