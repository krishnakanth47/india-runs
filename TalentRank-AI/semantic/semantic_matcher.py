"""
TalentRank AI — Stage 2: Semantic Matcher
===========================================
Sentence Transformer-based semantic similarity scoring.
Runs ONLY on Top-5000 candidates from Stage 1.
Uses all-MiniLM-L6-v2 loaded from local models/ directory.
No internet access required during ranking.
"""
import gc
import numpy as np
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional

from utils.logger import get_logger
from utils.helpers import load_config, get_candidate_skill_text
from utils.normalizer import MinMaxNormalizer
from parser.skill_taxonomy import expand_skills

logger = get_logger(__name__)


class SemanticMatcher:
    """
    Computes dense semantic similarity between JD and candidates.

    Uses sentence-transformers (all-MiniLM-L6-v2) to encode:
        - JD embedding text (once)
        - Candidate skill + title text (in batches)

    Returns cosine similarity score in [0, 1] for each candidate.

    The model MUST be pre-downloaded to models/ via setup_models.py.
    """

    def __init__(self, config_path: str = "config/config.yaml"):
        """
        Initialize the semantic matcher.

        Args:
            config_path: Path to config.yaml.
        """
        self.config = load_config(config_path)
        semantic_cfg = self.config.get("semantic", {})
        retrieval_cfg = self.config.get("retrieval", {})

        self.model_name = semantic_cfg.get("model_name", "all-MiniLM-L6-v2")
        self.batch_size = retrieval_cfg.get("embedding_batch_size", 64)
        self.max_tokens = semantic_cfg.get("max_candidate_text_tokens", 512)
        self.use_taxonomy_expansion = semantic_cfg.get("skill_expansion", True)

        model_dir = self.config.get("paths", {}).get("model_dir", f"models/{self.model_name}")
        self.model_path = str(Path(model_dir).resolve())

        self._model = None  # Lazy-loaded
        self._jd_embedding: Optional[np.ndarray] = None

        logger.info(
            f"SemanticMatcher initialized: model={self.model_name}, "
            f"batch_size={self.batch_size}, model_path={self.model_path}"
        )

    def _load_model(self):
        """Lazy-load the sentence transformer model from local disk."""
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
                local_path = Path(self.model_path)
                if local_path.exists():
                    logger.info(f"Loading model from local path: {self.model_path}")
                    self._model = SentenceTransformer(str(local_path))
                else:
                    logger.warning(
                        f"Local model not found at {self.model_path}. "
                        f"Run setup_models.py first. Falling back to HuggingFace download."
                    )
                    self._model = SentenceTransformer(self.model_name)
                logger.info("Sentence Transformer model loaded successfully.")
            except Exception as e:
                logger.error(f"Failed to load sentence transformer: {e}")
                raise RuntimeError(
                    f"Could not load embedding model. Run 'python setup_models.py' first. "
                    f"Error: {e}"
                )
        return self._model

    def encode_jd(self, jd_embedding_text: str) -> np.ndarray:
        """
        Encode the Job Description text into a dense embedding vector.
        Called once at the start of Stage 2.

        Args:
            jd_embedding_text: Rich JD text from JobRequirements.jd_embedding_text.

        Returns:
            1D numpy array (embedding vector).
        """
        model = self._load_model()
        # Expand skills in JD text if taxonomy expansion is enabled
        if self.use_taxonomy_expansion:
            # Extract skills from text and expand them
            jd_embedding_text = self._expand_text_skills(jd_embedding_text)

        self._jd_embedding = model.encode(
            jd_embedding_text,
            convert_to_numpy=True,
            normalize_embeddings=True,  # L2 normalize for cosine sim
            show_progress_bar=False,
        )
        logger.info(f"JD encoded: embedding shape={self._jd_embedding.shape}")
        return self._jd_embedding

    def score_candidates(
        self,
        candidates: List[Dict[str, Any]],
        jd_embedding: Optional[np.ndarray] = None,
    ) -> np.ndarray:
        """
        Score a list of candidates by semantic similarity to the JD.

        Args:
            candidates: List of candidate dicts (from Stage 1 results).
            jd_embedding: Pre-computed JD embedding. Uses stored one if None.

        Returns:
            1D numpy array of similarity scores in [0, 1], one per candidate.
        """
        if jd_embedding is not None:
            self._jd_embedding = jd_embedding

        if self._jd_embedding is None:
            raise ValueError("JD embedding not computed. Call encode_jd() first.")

        model = self._load_model()
        n = len(candidates)
        all_scores = np.zeros(n, dtype=np.float32)

        logger.info(f"Encoding {n} candidates in batches of {self.batch_size}...")

        for batch_start in range(0, n, self.batch_size):
            batch_end = min(batch_start + self.batch_size, n)
            batch = candidates[batch_start:batch_end]

            # Build text representations for this batch
            batch_texts = [self._build_candidate_embedding_text(c) for c in batch]

            # Encode batch
            batch_embeddings = model.encode(
                batch_texts,
                convert_to_numpy=True,
                normalize_embeddings=True,
                show_progress_bar=False,
                batch_size=self.batch_size,
            )

            # Cosine similarity: dot product of normalized vectors
            # Shape: (batch_size, embedding_dim) @ (embedding_dim,) = (batch_size,)
            batch_scores = np.dot(batch_embeddings, self._jd_embedding)
            batch_scores = np.clip(batch_scores, 0.0, 1.0)

            all_scores[batch_start:batch_end] = batch_scores

            if batch_end % 500 == 0 or batch_end == n:
                logger.debug(f"  Encoded {batch_end}/{n} candidates")

        gc.collect()
        logger.info(
            f"Semantic scoring complete: mean={all_scores.mean():.4f}, "
            f"max={all_scores.max():.4f}, min={all_scores.min():.4f}"
        )
        return all_scores

    def score_single(
        self,
        candidate: Dict[str, Any],
        jd_embedding: Optional[np.ndarray] = None,
    ) -> float:
        """
        Score a single candidate (for testing or incremental processing).

        Args:
            candidate: Candidate dictionary.
            jd_embedding: Pre-computed JD embedding.

        Returns:
            Float similarity score in [0, 1].
        """
        scores = self.score_candidates([candidate], jd_embedding)
        return float(scores[0])

    def _build_candidate_embedding_text(self, candidate: Dict[str, Any]) -> str:
        """
        Build the text representation of a candidate for embedding.
        Includes expanded skills, title, career context.

        Args:
            candidate: Candidate dictionary.

        Returns:
            Text string for encoding.
        """
        profile = candidate.get("profile", {})
        headline = profile.get("headline", "")
        current_title = profile.get("current_title", "")
        summary = profile.get("summary", "")[:300]  # Truncate long summaries

        # Get skills and expand via taxonomy
        skills = [s.get("name", "") for s in candidate.get("skills", []) if s.get("name")]
        if self.use_taxonomy_expansion:
            skills = expand_skills([s.lower() for s in skills])

        # Recent career titles (last 3 roles)
        career_titles = [
            j.get("title", "") for j in candidate.get("career_history", [])[:3]
        ]
        career_descriptions = [
            j.get("description", "")[:200] for j in candidate.get("career_history", [])[:2]
        ]

        # Certifications
        cert_names = [c.get("name", "") for c in candidate.get("certifications", [])]

        parts = [
            headline,
            current_title,
            " ".join(career_titles),
            " ".join(skills),
            " ".join(cert_names),
            " ".join(career_descriptions),
        ]

        text = " ".join(filter(None, parts))
        # Truncate to max tokens (rough char estimate: 4 chars/token)
        max_chars = self.max_tokens * 4
        return text[:max_chars]

    def _expand_text_skills(self, text: str) -> str:
        """
        Expand skill references in a text using the taxonomy.

        Args:
            text: Input text.

        Returns:
            Text with expanded skill terms appended.
        """
        from parser.skill_taxonomy import SKILL_TO_FAMILY
        import re

        extra_terms = []
        for skill in SKILL_TO_FAMILY.keys():
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text.lower()):
                family = SKILL_TO_FAMILY[skill]
                if family not in text.lower():
                    extra_terms.append(family)

        if extra_terms:
            return text + " " + " ".join(set(extra_terms))
        return text
