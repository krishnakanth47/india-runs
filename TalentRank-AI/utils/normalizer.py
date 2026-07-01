"""
TalentRank AI — Min-Max Normalizer
====================================
Provides deterministic, vectorised normalization utilities
used by all scoring modules before hybrid fusion.
"""
import numpy as np
from typing import List, Union


class MinMaxNormalizer:
    """
    Stateless Min-Max normalizer for converting raw scores to [0, 1] range.

    All methods are static / class-level to avoid state management overhead.
    """

    @staticmethod
    def normalize(value: float, min_val: float, max_val: float) -> float:
        """
        Normalize a single scalar value to [0, 1].

        Args:
            value: Raw score to normalize.
            min_val: Minimum expected value.
            max_val: Maximum expected value.

        Returns:
            Normalized score clamped to [0.0, 1.0].
        """
        if max_val == min_val:
            return 0.0
        normalized = (value - min_val) / (max_val - min_val)
        return float(np.clip(normalized, 0.0, 1.0))

    @staticmethod
    def normalize_array(values: List[float]) -> np.ndarray:
        """
        Normalize a list of values to [0, 1] using batch min-max.

        Args:
            values: List of raw scores.

        Returns:
            NumPy array of normalized scores.
        """
        arr = np.array(values, dtype=np.float32)
        min_val = arr.min()
        max_val = arr.max()
        if max_val == min_val:
            return np.zeros_like(arr)
        return (arr - min_val) / (max_val - min_val)

    @staticmethod
    def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
        """
        Clamp a value to [low, high] range.

        Args:
            value: Value to clamp.
            low: Lower bound.
            high: Upper bound.

        Returns:
            Clamped float value.
        """
        return float(max(low, min(high, value)))

    @staticmethod
    def log_normalize(value: float, scale: float = 100.0) -> float:
        """
        Log-normalize a non-negative value for right-skewed signals
        (e.g., saved_by_recruiters_30d, connection_count).

        Args:
            value: Raw non-negative value.
            scale: Expected upper bound (soft).

        Returns:
            Normalized score in [0, 1].
        """
        if value <= 0:
            return 0.0
        log_val = np.log1p(value)
        log_scale = np.log1p(scale)
        return float(np.clip(log_val / log_scale, 0.0, 1.0))

    @staticmethod
    def sigmoid(value: float, midpoint: float = 0.0, steepness: float = 1.0) -> float:
        """
        Sigmoid-normalized value for smooth penalty curves.

        Args:
            value: Raw input.
            midpoint: Center point of sigmoid.
            steepness: Controls curve sharpness.

        Returns:
            Float in (0, 1).
        """
        return float(1.0 / (1.0 + np.exp(-steepness * (value - midpoint))))
