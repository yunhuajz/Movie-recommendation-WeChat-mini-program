"""Recommender module with Strategy Pattern implementation."""
from .base import Recommender
from .registry import get_recommender, initialize_recommender

# Lazy import to avoid module loading issues during migrations
__all__ = ['Recommender', 'get_recommender', 'initialize_recommender']

# NCFRecommender is lazy-loaded to prevent circular import issues
_NCFRecommender = None

def __getattr__(name):
    global _NCFRecommender
    if name == 'NCFRecommender':
        if _NCFRecommender is None:
            from .ncf_recommender import NCFRecommender
            _NCFRecommender = NCFRecommender
        return _NCFRecommender
    raise AttributeError(f"module '{__name__}' has no attribute '{name}'")
