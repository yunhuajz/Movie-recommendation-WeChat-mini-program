"""Recommender module with Strategy Pattern implementation."""
from .base import Recommender
from .ncf_recommender import NCFRecommender
from .registry import get_recommender, initialize_recommender

__all__ = ['Recommender', 'NCFRecommender', 'get_recommender', 'initialize_recommender']
