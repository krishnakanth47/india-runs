"""
TalentRank AI — Candidate Streamer
=====================================
Memory-efficient ijson-based streaming of candidates.jsonl.
Yields one candidate at a time — never loads full dataset into RAM.
"""
import json
from pathlib import Path
from typing import Generator, Dict, Any, Optional

from utils.logger import get_logger
from utils.helpers import build_candidate_text

logger = get_logger(__name__)


class CandidateStreamer:
    """
    Streams candidates from a JSONL file one by one using ijson.

    Supports both .jsonl (one JSON object per line) and .json (array) formats.
    Falls back to line-by-line JSON parsing if ijson is unavailable.
    """

    def __init__(self, file_path: str):
        """
        Initialize the streamer.

        Args:
            file_path: Path to candidates.jsonl or sample_candidates.json.
        """
        self.file_path = Path(file_path)
        if not self.file_path.exists():
            raise FileNotFoundError(f"Candidate file not found: {file_path}")
        self._use_ijson = self._check_ijson()
        logger.info(f"CandidateStreamer initialized: {file_path} (ijson={self._use_ijson})")

    @staticmethod
    def _check_ijson() -> bool:
        """Check if ijson is available."""
        try:
            import ijson  # noqa: F401
            return True
        except ImportError:
            logger.warning("ijson not installed. Falling back to line-by-line JSON parsing.")
            return False

    def stream(self) -> Generator[Dict[str, Any], None, None]:
        """
        Yield candidate dictionaries one at a time.

        Yields:
            Dict[str, Any]: Single candidate profile dictionary.
        """
        suffix = self.file_path.suffix.lower()

        if suffix == ".jsonl":
            yield from self._stream_jsonl()
        elif suffix == ".json":
            yield from self._stream_json_array()
        else:
            logger.error(f"Unsupported file format: {suffix}")
            raise ValueError(f"Unsupported candidate file format: {suffix}")

    def _stream_jsonl(self) -> Generator[Dict[str, Any], None, None]:
        """Stream from a .jsonl file (one JSON object per line)."""
        count = 0
        errors = 0
        with open(self.file_path, "r", encoding="utf-8") as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                try:
                    candidate = json.loads(line)
                    if isinstance(candidate, dict) and "candidate_id" in candidate:
                        count += 1
                        yield candidate
                    else:
                        logger.warning(f"Line {line_num}: invalid candidate structure, skipping.")
                except json.JSONDecodeError as e:
                    errors += 1
                    if errors <= 5:
                        logger.warning(f"Line {line_num}: JSON parse error: {e}")
                    continue

        logger.info(f"Streamed {count} candidates ({errors} parse errors).")

    def _stream_json_array(self) -> Generator[Dict[str, Any], None, None]:
        """Stream from a .json file containing an array of candidates."""
        if self._use_ijson:
            yield from self._stream_json_array_ijson()
        else:
            yield from self._stream_json_array_fallback()

    def _stream_json_array_ijson(self) -> Generator[Dict[str, Any], None, None]:
        """Use ijson to stream a JSON array without loading it all into RAM."""
        import ijson
        count = 0
        with open(self.file_path, "rb") as f:
            for candidate in ijson.items(f, "item"):
                if isinstance(candidate, dict) and "candidate_id" in candidate:
                    count += 1
                    yield candidate
        logger.info(f"Streamed {count} candidates via ijson.")

    def _stream_json_array_fallback(self) -> Generator[Dict[str, Any], None, None]:
        """Fallback: load entire JSON array into RAM (for small sample files)."""
        logger.warning(
            "Loading entire JSON file into RAM (fallback mode). "
            "Install ijson for memory-efficient streaming."
        )
        with open(self.file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list):
            for candidate in data:
                if isinstance(candidate, dict) and "candidate_id" in candidate:
                    yield candidate
        logger.info(f"Loaded {len(data)} candidates from JSON array.")

    def stream_with_text(self) -> Generator[tuple, None, None]:
        """
        Yield (candidate_dict, text_blob) tuples for TF-IDF processing.

        The text_blob is a concatenated string of all searchable fields,
        built by build_candidate_text() from utils.helpers.

        Yields:
            Tuple[Dict[str, Any], str]: (candidate, text_blob)
        """
        for candidate in self.stream():
            text = build_candidate_text(candidate)
            yield candidate, text

    def count(self) -> int:
        """
        Count total candidates in the file (requires full pass).

        Returns:
            Total number of valid candidates.
        """
        count = 0
        for _ in self.stream():
            count += 1
        return count
